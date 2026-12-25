"""GLM (Zhipu AI) provider using the core httpx dependency.

The Zhipu chat API is OpenAI-compatible.  Calling it directly avoids the
``zhipuai`` SDK's pinned, vulnerable PyJWT transitive dependency.  An
optional ``http_client`` is accepted for deterministic transport tests.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

from nexus.providers.base import (
    BaseLLMProvider,
    LLMMessage,
    LLMResponse,
    ProviderAuthError,
    ProviderError,
    ProviderNotAvailableError,
    ProviderTimeoutError,
)

_DEFAULT_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"


class GLMProvider(BaseLLMProvider):
    name = "glm"
    default_model = "glm-4-flash"

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        http_client: httpx.Client | None = None,
        **_kwargs: Any,
    ) -> None:
        super().__init__(model=model, api_key=api_key, base_url=base_url)
        self._http_client = http_client

    def _resolve_api_key(self) -> str:
        api_key = self._api_key or os.environ.get("ZHIPUAI_API_KEY")
        if not api_key:
            raise ProviderNotAvailableError(
                "ZHIPUAI_API_KEY is not set. Configure the GLM provider API key."
            )
        return api_key

    def _complete(
        self,
        messages: list[LLMMessage],
        *,
        temperature: float,
        max_tokens: int | None,
        timeout: float | None,
        **kwargs: Any,
    ) -> LLMResponse:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [m.to_dict() for m in messages],
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)

        url = f"{(self._base_url or _DEFAULT_BASE_URL).rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._resolve_api_key()}",
            "Content-Type": "application/json",
        }
        try:
            if self._http_client is not None:
                response = self._http_client.post(url, json=payload, headers=headers)
            else:
                client_kwargs: dict[str, Any] = {}
                if timeout is not None:
                    client_kwargs["timeout"] = timeout
                with httpx.Client(**client_kwargs) as client:
                    response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
        except httpx.TimeoutException as exc:
            raise ProviderTimeoutError(f"GLM request timed out: {exc}") from exc
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code in (401, 403):
                raise ProviderAuthError(
                    f"GLM authentication failed: HTTP {exc.response.status_code}"
                ) from exc
            raise ProviderError(
                f"GLM request failed: HTTP {exc.response.status_code}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderError(f"GLM request failed: {exc}") from exc

        try:
            choice = data["choices"][0]
            content = choice["message"].get("content") or ""
            usage = data.get("usage") or {}
            return LLMResponse(
                content=content,
                model=self.model,
                provider=self.name,
                prompt_tokens=int(usage.get("prompt_tokens", 0)),
                completion_tokens=int(usage.get("completion_tokens", 0)),
                finish_reason=choice.get("finish_reason"),
                raw=data,
            )
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ProviderError(f"GLM returned an unexpected response: {exc}") from exc


__all__ = ["GLMProvider"]
