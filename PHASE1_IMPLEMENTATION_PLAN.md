# Phase 1 Implementation Plan: BioNexus Web Application Foundation

**Source Architecture**: Architect design document (completed)
**Complexity**: Medium
**Approach**: TDD (Test-Driven Development) - Write tests first, then implement
**Quality Gates**: 80%+ test coverage, ruff clean, mypy strict, conventional commits

---

## Phase 1: Foundation (Week 1-2)

### Task 1.1: Monorepo Scaffolding & CI/CD Setup

| File | Action | Why |
|------|--------|-----|
| `frontend/package.json` | CREATE | Vite + TypeScript + Vitest + ESLint config |
| `frontend/tsconfig.json` | CREATE | Strict TypeScript config |
| `frontend/vite.config.ts` | CREATE | Vite build configuration |
| `frontend/vitest.config.ts` | CREATE | Vitest test configuration |
| `frontend/.eslintrc.json` | CREATE | ESLint rules matching project standards |
| `frontend/.prettierrc` | CREATE | Prettier formatting |
| `frontend/src/index.html` | CREATE | HTML entry point |
| `frontend/src/main.ts` | CREATE | App bootstrap |
| `frontend/src/styles/variables.css` | CREATE | Design tokens (science theme) |
| `frontend/src/styles/reset.css` | CREATE | CSS reset |
| `frontend/src/styles/components.css` | CREATE | Component styles |
| `frontend/src/styles/layout.css` | CREATE | Layout utilities |
| `.github/workflows/ci.yml` | CREATE | CI pipeline (ruff, mypy, pytest, vitest, eslint, tsc) |
| `.github/workflows/deploy.yml` | CREATE | Deployment workflow |
| `docker-compose.yml` | CREATE | Local dev stack (frontend, API, Redis) |
| `.env.example` | CREATE | Environment template |
| `Makefile` | CREATE | Common commands |

**Tests First (TDD):**
- `frontend/tests/unit/config.test.ts` - Test Vite/TypeScript config validity
- `frontend/tests/unit/styles.test.ts` - Test CSS variables load correctly

**Validation:**
```bash
cd frontend && npm install && npm run typecheck && npm run lint && npm run test
```

---

### Task 1.2: API Foundation - FastAPI App Factory & Config

| File | Action | Why |
|------|--------|-----|
| `api/pyproject.toml` | CREATE | Python project config (ruff, mypy, pytest) |
| `api/requirements.txt` | CREATE | Production dependencies |
| `api/requirements-dev.txt` | CREATE | Dev dependencies |
| `api/Dockerfile` | CREATE | API container |
| `api/app/__init__.py` | CREATE | Package init |
| `api/app/main.py` | CREATE | FastAPI app factory |
| `api/app/config.py` | CREATE | Settings (pydantic-settings) |
| `api/app/middleware/__init__.py` | CREATE | Middleware package |
| `api/app/middleware/rate_limit.py` | CREATE | Rate limiting (port from nexus/api/rate_limiter.py) |
| `api/app/middleware/auth.py` | CREATE | Authentication (port from nexus/api/app.py) |
| `api/app/middleware/logging.py` | CREATE | Request logging |
| `api/app/middleware/cors.py` | CREATE | CORS config |

**Tests First (TDD):**
- `api/tests/unit/test_config.py` - Test config loading, env overrides
- `api/tests/unit/test_rate_limiter.py` - Test RateLimiter class
- `api/tests/unit/test_auth.py` - Test API key validation
- `api/tests/integration/test_health.py` - Test /health, /ready endpoints

**Validation:**
```bash
cd api && pip install -r requirements-dev.txt && ruff check . && mypy --strict . && pytest -v --cov=app --cov-fail-under=80
```

---

### Task 1.3: CLI Bridge Service (Subprocess Wrapper)

| File | Action | Why |
|------|--------|-----|
| `api/app/services/__init__.py` | CREATE | Services package |
| `api/app/services/cli_bridge.py` | CREATE | Secure subprocess wrapper |
| `api/app/services/nexus.py` | CREATE | Nexus CLI integration |
| `api/app/services/biokit.py` | CREATE | BioKit CLI integration |
| `api/app/exceptions/__init__.py` | CREATE | Exceptions package |
| `api/app/exceptions/cli_errors.py` | CREATE | CLI-specific errors |
| `api/app/exceptions/api_errors.py` | CREATE | API error definitions |
| `api/app/utils/validation.py` | CREATE | Input validation |
| `api/app/utils/security.py` | CREATE | Security helpers |

**Tests First (TDD):**
- `api/tests/unit/test_cli_bridge.py` - Test subprocess execution, timeouts, validation
- `api/tests/unit/test_nexus_service.py` - Test Nexus CLI integration
- `api/tests/unit/test_biokit_service.py` - Test BioKit CLI integration

**Validation:**
```bash
cd api && pytest tests/unit/test_cli_bridge.py tests/unit/test_nexus_service.py tests/unit/test_biokit_service.py -v
```

---

### Task 1.4: Shared Type Definitions

| File | Action | Why |
|------|--------|-----|
| `shared/schemas/query.json` | CREATE | Query request/response JSON Schema |
| `shared/schemas/biokit.json` | CREATE | BioKit tool JSON Schema |
| `frontend/src/types/api.ts` | CREATE | TypeScript types from schemas |
| `frontend/src/types/query.ts` | CREATE | Query/result types |
| `frontend/src/types/biokit.ts` | CREATE | BioKit tool types |

**Tests First (TDD):**
- `frontend/tests/unit/types.test.ts` - Test type generation from schemas

**Validation:**
```bash
cd frontend && npm run typecheck
```

---

### Task 1.5: Frontend Foundation - Vite + TS + CSS Setup

| File | Action | Why |
|------|--------|-----|
| `frontend/src/components/QueryInterface.ts` | CREATE | Main query input component |
| `frontend/src/components/ResultsPanel.ts` | CREATE | Results display component |
| `frontend/src/components/EvidenceViewer.ts` | CREATE | Evidence/provenance component |
| `frontend/src/components/ConfidenceIndicator.ts` | CREATE | Confidence scoring component |
| `frontend/src/components/BioKitPanel.ts` | CREATE | BioKit tools access component |
| `frontend/src/components/SequenceViewer.ts` | CREATE | DNA/protein visualization |
| `frontend/src/components/LoadingState.ts` | CREATE | Loading/progress component |
| `frontend/src/components/ErrorBoundary.ts` | CREATE | Error display component |
| `frontend/src/components/Toolbar.ts` | CREATE | Action toolbar component |
| `frontend/src/services/api.ts` | CREATE | API client (fetch wrapper) |
| `frontend/src/services/storage.ts` | CREATE | Local storage for history |
| `frontend/src/utils/format.ts` | CREATE | Scientific formatting |
| `frontend/src/utils/validation.ts` | CREATE | Input validation |
| `frontend/src/utils/visualization.ts` | CREATE | D3/Canvas helpers |

**Tests First (TDD):**
- `frontend/tests/unit/components/QueryInterface.test.ts` - Test query input
- `frontend/tests/unit/components/ResultsPanel.test.ts` - Test results display
- `frontend/tests/unit/components/ConfidenceIndicator.test.ts` - Test confidence display
- `frontend/tests/unit/services/api.test.ts` - Test API client
- `frontend/tests/unit/utils/format.test.ts` - Test formatting utils

**Validation:**
```bash
cd frontend && npm run test && npm run typecheck && npm run lint
```

---

## Phase 1 Exit Criteria

- [ ] CI pipeline passes (ruff, mypy strict, pytest 80%+, vitest 80%+, eslint, tsc)
- [ ] Frontend dev server runs (`npm run dev`)
- [ ] API runs locally (`uvicorn app.main:app --reload`)
- [ ] Docker compose brings up full stack
- [ ] Rate limiting, auth, logging middleware functional
- [ ] CLI Bridge executes Nexus/BioKit commands securely
- [ ] Shared types compile in both frontend and API

---

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| CLI subprocess security | Medium | High | Strict allowlist, no shell=True, input sanitization |
| Type sharing between FE/BE | Medium | Medium | JSON Schema as source of truth, codegen |
| Existing nexus/api integration | Low | High | Port incrementally, keep tests passing |
| Rate limiter porting | Low | Medium | Reuse existing battle-tested code |
| CI pipeline complexity | Medium | Medium | Start simple, add stages incrementally |

---

## Dependencies

```
Task 1.1 (Scaffolding) → Task 1.2 (API Foundation) → Task 1.3 (CLI Bridge) → Task 1.4 (Shared Types) → Task 1.5 (Frontend Components)
                ↓
         Task 1.1 also enables → CI/CD (parallel with all)
```

---

## Next Steps

1. **Start Task 1.1**: Create monorepo scaffolding with CI/CD
2. **Write tests first** for each component before implementation
3. **Run code review** after each task completion
4. **Commit with conventional commits** after validation passes