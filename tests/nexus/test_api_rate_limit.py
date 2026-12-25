"""Step 4 regression tests for API rate limiting.

Covers the mandated behaviors from ``STEP 4 — RATE LIMITI.txt`` (B01-B15):

- B01  environment-variable overrides for the rate-limit settings
- B02  rate limiting disabled -> requests continue normally
- B03  request under the limit -> succeeds
- B04  request at the limit -> succeeds (boundary)
- B05  request above the limit -> 429
- B06  429 includes ``Retry-After``
- B07  429 includes ``X-Correlation-ID``
- B08  rate-limit state is isolated between identities
- B09  the same API key is limited collectively (across both auth headers)
- B10  dev-mode IP-based limiting when no API key is configured
- B11  health endpoints are not rate-limited
- B12  the root endpoint is not rate-limited
- B13  OPTIONS requests are not rate-limited
- B14  security headers remain present on 429 responses
- B15  secrets are not exposed in 429 responses or logs

Auth note: Step 3 authentication accepts a single configured key
(``config.api.api_key``).  Because only one credential can pass auth,
"separate API keys" (B08) is asserted at the limiter level — the limiter keys
each fingerprint to its own bucket — while the HTTP layer proves that a
*valid* key is identity-fingerprinted (never the raw key) in B15.
"""

from __future__ import annotations

import dataclasses
import logging
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from nexus.api.app import app, set_rate_limiter
from nexus.api.rate_limiter import RateLimiter
from nexus.core.config import config

# Functional endpoint that is rate-limited when auth is configured.
PROTECTED_URL = "/api/agents"
HEALTH_URL = "/api/health"
BIONEXUS_HEALTH_URL = "/api/bionexus/health"
ROOT_URL = "/"


@pytest.fixture()
def clean_config() -> Iterator[None]:
    """Snapshot config and the process-global limiter; restore after each test.

    ``apply_env_overrides()`` mutates ``config.rate_limit`` in place, so a
    value snapshot (``dataclasses.replace``) plus reassignment is required to
    keep state from leaking across test modules.
    """
    import nexus.core.config as cfg_module

    saved_rate_limit = dataclasses.replace(cfg_module.config.rate_limit)
    saved_api = dataclasses.replace(cfg_module.config.api)
    set_rate_limiter(None)
    try:
        yield
    finally:
        cfg_module.config.rate_limit = saved_rate_limit
        cfg_module.config.api = saved_api
        set_rate_limiter(None)


@pytest.fixture()
def api_key_enabled(clean_config) -> Iterator[str]:
    """Rate limiting on, generous limit; returns the configured key."""
    test_key = "test-api-key-12345"
    config.api.api_key = test_key
    config.rate_limit.enabled = True
    config.rate_limit.max_requests = 10
    config.rate_limit.window_seconds = 60
    config.rate_limit.max_identities = 1000
    set_rate_limiter(None)
    yield test_key


@pytest.fixture()
def api_key_strict_limit(clean_config) -> Iterator[str]:
    """Rate limiting on with a 2-request window for boundary tests."""
    test_key = "strict-key-67890"
    config.api.api_key = test_key
    config.rate_limit.enabled = True
    config.rate_limit.max_requests = 2
    config.rate_limit.window_seconds = 60
    config.rate_limit.max_identities = 1000
    set_rate_limiter(None)
    yield test_key


@pytest.fixture()
def dev_mode_ip_limited(clean_config) -> Iterator[None]:
    """No API key configured -> dev mode, IP-based identity, 2-request limit."""
    config.api.api_key = ""
    config.rate_limit.enabled = True
    config.rate_limit.max_requests = 2
    config.rate_limit.window_seconds = 60
    config.rate_limit.max_identities = 1000
    set_rate_limiter(None)
    yield


def _drain(c: TestClient, headers: dict[str, str], n: int = 2) -> None:
    """Send *n* allowed requests so the next one in the same window is 429."""
    for _ in range(n):
        c.get(PROTECTED_URL, headers=headers)


# ── B02: disabled -> normal service ──────────────────────────────────


class TestB02_RateLimitDisabled:
    def test_disabled_rate_limit_allows_requests(self, clean_config) -> None:
        config.rate_limit.enabled = False  # default
        config.api.api_key = "some-key"
        config.rate_limit.max_requests = 1  # would block if enabled
        set_rate_limiter(None)

        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": "Bearer some-key"}
        for _ in range(3):
            assert c.get(PROTECTED_URL, headers=headers).status_code == 200


# ── B03 / B04: under and at the limit succeed ────────────────────────


class TestB03_UnderLimitSucceeds:
    def test_requests_under_limit_return_200(self, api_key_enabled: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_enabled}"}
        for i in range(5):  # limit is 10
            r = c.get(PROTECTED_URL, headers=headers)
            assert r.status_code == 200, f"request {i + 1} should succeed, got {r.status_code}"


class TestB04_AtLimitSucceeds:
    def test_exactly_max_requests_succeeds(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        assert c.get(PROTECTED_URL, headers=headers).status_code == 200  # 1st (limit)
        assert c.get(PROTECTED_URL, headers=headers).status_code == 200  # 2nd (limit)
        assert c.get(PROTECTED_URL, headers=headers).status_code == 429  # 3rd


# ── B05: above the limit -> 429 ──────────────────────────────────────


class TestB05_AboveLimitReturns429:
    def test_request_exceeding_limit_returns_429(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        assert c.get(PROTECTED_URL, headers=headers).status_code == 429


# ── B06: 429 carries Retry-After ─────────────────────────────────────


class TestB06_429HasRetryAfter:
    def test_429_has_retry_after_header(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(PROTECTED_URL, headers=headers)
        assert r.status_code == 429
        assert "Retry-After" in r.headers, "429 must set Retry-After"
        retry_after = int(r.headers["Retry-After"])
        assert 1 <= retry_after <= 61  # window_seconds + 1


# ── B07: 429 carries the correlation ID ──────────────────────────────


class TestB07_429HasCorrelationID:
    def test_429_has_correlation_id_header(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(PROTECTED_URL, headers=headers)
        assert r.status_code == 429
        assert "X-Correlation-ID" in r.headers, "429 must set X-Correlation-ID"
        assert len(r.headers["X-Correlation-ID"]) >= 8

    def test_429_correlation_id_matches_body(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(PROTECTED_URL, headers=headers)
        assert r.headers["X-Correlation-ID"] == r.json()["correlation_id"]


# ── B08: state is isolated between identities ────────────────────────


class TestB08_IdentityIsolation:
    def test_distinct_identities_have_independent_buckets(self, clean_config) -> None:
        """Two different API keys (fingerprints) never share a bucket.

        Auth accepts only the single configured key, so independence is a
        property of the limiter itself: each identity tracks its own window.
        """
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        id_a = "key:" + RateLimiter.fingerprint("key-one-11111")
        id_b = "key:" + RateLimiter.fingerprint("key-two-22222")

        assert limiter.check(id_a)[0] is True  # A's single allowed request
        assert limiter.check(id_a)[0] is False  # A now over limit
        assert limiter.check(id_b)[0] is True  # B is unaffected by A


# ── B09: same key is limited collectively ─────────────────────────────


class TestB09_SameKeyCollective:
    def test_same_key_shared_across_auth_headers(self, api_key_strict_limit: str) -> None:
        """Bearer and X-API-Key carrying the same key resolve to one bucket.

        Limit is 2. Two requests via Bearer fill the shared count; the very
        next request presenting the *same key through the other header* is
        still over the limit (429), proving both headers map to one identity.
        """
        c = TestClient(app, raise_server_exceptions=False)
        _drain(c, {"Authorization": f"Bearer {api_key_strict_limit}"})  # count -> 2
        # Same key via the other header -> same fingerprint -> shared count.
        assert c.get(PROTECTED_URL, headers={"X-API-Key": api_key_strict_limit}).status_code == 429
        # Back via Bearer -> still over the shared limit.
        assert (
            c.get(PROTECTED_URL, headers={"Authorization": f"Bearer {api_key_strict_limit}"}).status_code
            == 429
        )


# ── B10: dev-mode IP-based limiting ───────────────────────────────────


class TestB10_DevModeIPBased:
    def test_ip_identity_when_no_api_key(self, dev_mode_ip_limited) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        # No key, no auth header -> IP identity; max_requests=2
        assert c.get(PROTECTED_URL).status_code == 200
        assert c.get(PROTECTED_URL).status_code == 200
        assert c.get(PROTECTED_URL).status_code == 429

    def test_distinct_forwarded_ips_get_independent_buckets(
        self, dev_mode_ip_limited
    ) -> None:
        """With no key, a trusted proxy's X-Forwarded-For yields per-IP buckets."""
        config.api.trusted_proxies = ["testclient"]
        set_rate_limiter(None)
        c = TestClient(app, raise_server_exceptions=False)

        h_a = {"X-Forwarded-For": "1.2.3.4"}
        h_b = {"X-Forwarded-For": "5.6.7.8"}
        assert c.get(PROTECTED_URL, headers=h_a).status_code == 200
        assert c.get(PROTECTED_URL, headers=h_a).status_code == 200
        assert c.get(PROTECTED_URL, headers=h_a).status_code == 429  # 1.2.3.4 bucket full
        assert c.get(PROTECTED_URL, headers=h_b).status_code == 200  # 5.6.7.8 still allowed


# ── B11: health endpoints bypass rate limiting ────────────────────────


class TestB11_HealthNotLimited:
    def test_health_bypasses_rate_limit(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        assert c.get(PROTECTED_URL, headers=headers).status_code == 429  # limited path
        assert c.get(HEALTH_URL, headers=headers).status_code == 200  # not limited
        assert c.get(BIONEXUS_HEALTH_URL, headers=headers).status_code == 200  # not limited


# ── B12: root endpoint bypasses rate limiting ────────────────────────


class TestB12_RootNotLimited:
    def test_root_bypasses_rate_limit(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(ROOT_URL, headers=headers)
        assert r.status_code == 200
        assert "text/html" in r.headers.get("content-type", "")


# ── B13: OPTIONS bypasses rate limiting ───────────────────────────────


class TestB13_OptionsNotLimited:
    def test_options_bypasses_rate_limit(self, api_key_strict_limit: str) -> None:
        """The middleware routes OPTIONS around auth and the limiter.

        ``/api/agents`` is a GET-only route, so OPTIONS comes back 405 from
        the route itself — the point is that it is *never* 429, and that
        repeating OPTIONS does not consume the identity's request budget.
        """
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        for _ in range(5):
            r = c.options(PROTECTED_URL, headers=headers)
            assert r.status_code != 429, "OPTIONS must not be rate-limited"
        # Full GET budget (limit 2) is still intact after repeated OPTIONS.
        assert c.get(PROTECTED_URL, headers=headers).status_code == 200
        assert c.get(PROTECTED_URL, headers=headers).status_code == 200
        assert c.get(PROTECTED_URL, headers=headers).status_code == 429


# ── B14: security headers survive on 429 ─────────────────────────────


class TestB14_SecurityHeadersOn429:
    def test_429_keeps_security_headers(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(PROTECTED_URL, headers=headers)
        assert r.status_code == 429
        assert r.headers.get("X-Content-Type-Options") == "nosniff"
        assert r.headers.get("X-Frame-Options") == "DENY"
        assert "Strict-Transport-Security" in r.headers
        assert r.headers.get("Cache-Control") == "no-store"
        assert "X-Correlation-ID" in r.headers
        assert "Retry-After" in r.headers


# ── B15: no secrets in 429 responses or logs ─────────────────────────


class TestB15_NoSecretExposure:
    def test_429_body_omits_api_key(self, api_key_strict_limit: str) -> None:
        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
        _drain(c, headers)
        r = c.get(PROTECTED_URL, headers=headers)
        assert r.status_code == 429
        body = r.json()
        assert api_key_strict_limit not in str(body), "raw key must never appear in the body"
        assert body["error"] == "Rate limit exceeded."
        assert "correlation_id" in body

    def test_429_log_uses_fingerprint_not_raw_key(self, api_key_strict_limit: str) -> None:
        """The 429 warning log records the key fingerprint, never the raw key.

        ``nexus.core.logging`` disables propagation on the ``nexus`` logger, so
        caplog (attached at the root) cannot see these records; a temporary
        handler on the exact ``nexus.api`` logger is required.
        """
        logger = logging.getLogger("nexus.api")
        captured: list[logging.LogRecord] = []
        handler = logging.Handler()
        handler.emit = lambda record: captured.append(record)
        saved_level = logger.level
        logger.addHandler(handler)
        logger.setLevel(logging.WARNING)
        try:
            c = TestClient(app, raise_server_exceptions=False)
            headers = {"Authorization": f"Bearer {api_key_strict_limit}"}
            _drain(c, headers)
            c.get(PROTECTED_URL, headers=headers)  # triggers the 429 + warning

            assert captured, "expected the rate-limit warning to be logged"
            warnings = [
                rec
                for rec in captured
                if "Rate limit exceeded" in rec.getMessage()
            ]
            assert warnings, "rate-limit warning not found in captured records"
            message = warnings[0].getMessage()
            assert api_key_strict_limit not in message, "raw key must never be logged"
            assert "identity=key:" in message, "log should carry the key fingerprint"
            fp = RateLimiter.fingerprint(api_key_strict_limit)
            assert fp in message
        finally:
            logger.removeHandler(handler)
            logger.setLevel(saved_level)


# ── Expired windows reset (deterministic, no sleep) ──────────────────


class TestExpiredWindowResets:
    def test_expired_window_allows_requests_again(self, clean_config) -> None:
        class ControlledClock:
            def __init__(self) -> None:
                import time as _time

                self.now = _time.monotonic()

            def __call__(self) -> float:
                return self.now

        clock = ControlledClock()
        config.api.api_key = "test-clock-key"
        config.rate_limit.enabled = True
        config.rate_limit.max_requests = 1
        config.rate_limit.window_seconds = 60
        config.rate_limit.max_identities = 1000
        # Params must match config or app._get_rate_limiter() rebuilds the
        # global and drops our controlled clock.
        set_rate_limiter(
            RateLimiter(max_requests=1, window_seconds=60, clock=clock, max_identities=1000)
        )

        c = TestClient(app, raise_server_exceptions=False)
        headers = {"Authorization": "Bearer test-clock-key"}

        assert c.get(PROTECTED_URL, headers=headers).status_code == 200  # 1st
        assert c.get(PROTECTED_URL, headers=headers).status_code == 429  # over limit

        clock.now += 61  # advance past the window
        assert c.get(PROTECTED_URL, headers=headers).status_code == 200  # new window


# ── B01: environment-variable overrides + config defaults ────────────


class TestB01_EnvOverrides:
    """Documented BIO_NEXUS_RATE_LIMIT_* variables must actually take effect.

    ``apply_env_overrides()`` runs on ``BioNexus()`` construction, so building
    the app under a patched environment is the honest end-to-end check.
    """

    def test_default_rate_limit_settings(self, clean_config) -> None:
        """Sensible local/dev defaults — asserted on a fresh instance so the
        check is independent of any global-config mutation by earlier tests."""
        from nexus.core.config import RateLimitSettings

        settings = RateLimitSettings()
        assert settings.enabled is False
        assert settings.max_requests == 100
        assert settings.window_seconds == 60
        assert settings.max_identities == 10000

    def test_env_override_enabled(self, clean_config, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BIO_NEXUS_RATE_LIMIT_ENABLED", "true")
        from nexus.application.app import BioNexus

        BioNexus()
        assert config.rate_limit.enabled is True

    def test_env_override_numeric_fields(
        self, clean_config, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BIO_NEXUS_RATE_LIMIT_MAX_REQUESTS", "42")
        monkeypatch.setenv("BIO_NEXUS_RATE_LIMIT_WINDOW_SECONDS", "30")
        monkeypatch.setenv("BIO_NEXUS_RATE_LIMIT_MAX_IDENTITIES", "5000")
        from nexus.application.app import BioNexus

        BioNexus()
        assert config.rate_limit.max_requests == 42
        assert config.rate_limit.window_seconds == 30
        assert config.rate_limit.max_identities == 5000

    def test_invalid_numeric_env_values_are_ignored(
        self, clean_config, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BIO_NEXUS_RATE_LIMIT_MAX_REQUESTS", "not-a-number")
        before = config.rate_limit.max_requests
        from nexus.application.app import BioNexus

        BioNexus()
        # Invalid value is skipped: the config keeps whatever it held before.
        assert config.rate_limit.max_requests == before
