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
