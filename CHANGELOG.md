## v0.4.0 (2026-12-22)

### Breaking changes

- Move the template to Python 3.14 (`>=3.14,<3.15`) and Debian 13. Generated projects need Python 3.14.

### Fix

- **docker**: remove pip from the runtime image

### Dependencies

- Require FastAPI 0.167.0, scalar-fastapi 1.14.0 and Ruff 0.17.7 or later. Use uv 0.14.0 in the Docker build.

## v0.3.0 (2026-12-16)

### Pull request demos

- Record browser interactions with captions, highlighted controls and shorter waits. The optional recorder runs locally and produces an MP4 that reviewers can play in a GitHub pull request.
- Show the underlying error if FFmpeg cannot start.

### Dependencies

- Update FastAPI to 0.165.2, Uvicorn to 0.56.0, pydantic-settings to 2.16.4 and colorlog to 6.12.0.
- Update pytest to 9.2.0 and Ruff to 0.17.6. Use uv 0.13.15 in the Docker build and require uv_build 0.13.13 or later within the 0.x series.

## v0.2.0 (2026-12-14)

### Feat

- **copier**: generate a named project from the template

## v0.1.0 (2026-12-14)

### Feat

- **ci**: release from the changelog when dev reaches main
- **api**: return every error as RFC 9457 problem details
- **logging**: add the request ID to every log line of a request
- **ci**: scan for vulnerabilities and smoke test the container
- **logging**: keep extra fields and tracebacks in JSON logs
- **skills**: install from source catalog
- **mcp**: add secured HTTP and stdio adapters
- **diagrams**: expand reusable component library
- **core**: add operational API baseline
- initialize fastapi template

### Fix

- **logging**: give CORS preflight requests a request ID
- **ci**: skip links to locally installed skills
- **docker**: apply Debian security updates in the runtime image
- **quality**: close gaps found in review
- **tests**: register the pytest lane contract before marker selection
- **deps**: align pytest and pytest-asyncio ranges

### Refactor

- **config**: stop repeating the version in environment files
- **types**: annotate async context managers as AsyncGenerator
- **system**: share application metadata contract
