# Agents Guide — link_checker

## Project Overview

**link_checker** is a Python utility that asynchronously checks HTTP status codes for a list of URLs. It supports multiple input methods: command-line arguments, file-based lists, or stdin piping.

### Technology Stack
- **Python**: 3.14+
- **Poetry**: Dependency management
- **Key dependencies**: `aiohttp` (async HTTP), `loguru` (logging)

### Architecture

```
src/
├── main.py              # Entry point, argument parsing, input handling
└── services/
    └── link_checker_service.py  # Core async URL checking logic
```

**Key components**:

| Symbol | Responsibility |
|--------|---------------|
| `LinkCheckerService` | Core service class for URL checking |
| `main()` / `main_async()` | Entry point orchestration |
| `_check_url()` | Individual URL HTTP request and status extraction |
| `read_urls_from_file()` | File-based input parsing |
| `parse_args()` | CLI argument handling |

### Core Flow

```
main() ──► parse_args() ──► read_urls()
                                    │
                                    ▼
                               LinkCheckerService(urls)
                                    │
                                    ▼
                         check_urls_async() (asyncio.gather)
                                    │
                                    ▼
                              _check_url() × N ──► [(url, status)]
```

## Usage Patterns

### Command-Line Usage

```bash
# Direct URLs
python -m src.main --urls "https://example.com" "https://test.org"

# From file (one URL per line, # for comments)
python -m src.main -f urls.txt

# Interactive stdin input
python -m src.main

# Pipe mode
cat urls.txt | python -m src.main
```

### Programmatic Usage

```python
from src.services.link_checker_service import LinkCheckerService

async def check(urls: list[str]) -> None:
    service = LinkCheckerService(urls)
    results = await service.check_urls_async()
    for url, status in results:
        print(f"{url}: {status}")
```

## Coding Standards

- **Type hints**: Full type annotations (e.g., `list[tuple[str, int]]`)
- **Error handling**: `aiohttp` errors mapped to HTTP 500; exceptions logged via `loguru`
- **Logging**: All significant operations use `logger.info()` / `logger.error()`
- **Async patterns**: `async with` for session/context management

## Key Directives for Agents

### ✅ DO
- Use `codegraph_codegraph_explore` FIRST to understand the architecture
- Respect the async event loop lifecycle (create in `main()`, close in `finally`)
- Handle `aiohttp` errors by returning status 500 and logging
- Parse comments from input files (lines starting with `#`)

### ⚠️ AWARENESS
- **Connector limits**: `TCPConnector(limit=max_concurrent)` controls parallel requests
- **DNS caching**: Results cached for 300 seconds in connector
- **Timeout**: Default 10 seconds per request (`ClientTimeout(total=self._timeout)`)
- **Session lifecycle**: Managed via `async with session` context manager

### ❌ DON'T
- Don't modify the event loop directly outside `main()`
- Don't ignore exceptions from `_check_url()` — they become status 500
- Don't add URLs to results if status is 200 (only non-success codes are returned)

## Testing Guidelines

### Test Structure Pattern

```python
import pytest
from src.services.link_checker_service import LinkCheckerService

@pytest.mark.asyncio
async def test_success_url():
    urls = ["https://example.com"]
    service = LinkCheckerService(urls, timeout_s=5, max_concurrent=2)
    results = await service.check_urls_async()
    # results should be empty for successful (200) URLs

@pytest.mark.asyncio
async def test_failed_url():
    urls = ["https://invalid.example"]
    service = LinkCheckerService(urls, timeout_s=5, max_concurrent=2)
    results = await service.check_urls_async()
    assert len(results) == 1  # Failed URL included in results
```

### Fixture Recommendations

```python
@pytest.fixture
def sample_urls():
    return [
        "https://httpbin.org/status/200",
        "https://httpbin.org/status/404",
        "https://httpbin.org/status/500",
    ]

@pytest.fixture
def link_checker(sample_urls):
    return LinkCheckerService(
        sample_urls,
        timeout_s=10,
        max_concurrent=3,
    )
```

## Common Tasks & Implementations

### Adding a New Service Method

1. Define in `src/services/link_checker_service.py`
2. Update `check_urls_async()` if needed to include new results
3. Ensure proper async/await throughout
4. Add tests in test directory

### Config Changes

- **Timeout**: Modify `timeout_s` parameter in constructor
- **Concurrency**: Modify `max_concurrent` parameter in constructor
- **Format changes**: Update CLI parser in `main.py`

## Dependencies & Installation

```bash
# Install all (including dev)
poetry install --no-interaction --no-ansi

# Install production only
poetry install --no-dev

# Specific version check
poetry show aiohttp
```

### Poetry Configuration

| Section | Purpose |
|---------|---------|
| `dependencies` | Production runtime (aiohttp, loguru) |
| `dev` group | Testing and linting tools |
| `pytest-asyncio` | Async test runner integration |

## Environment & Tools

### Formatters & Linters
- **black** (line-length=100)
- **flake8**, **isort**, **ruff**

### Type Checking
- **pyrightconfig.json** for Pyright/Pyre type checking

### Python Version
- Requires Python >= 3.14, < 4.0

## File Locations Summary

| Path | Purpose |
|------|---------|
| `src/main.py` | Entry point and CLI handling |
| `src/services/link_checker_service.py` | Core async logic |
| `pyproject.toml` | Project metadata & dependencies |
| `poetry.lock` | Locked dependency versions |
| `.flake8`, `.editorconfig` | Quality configuration |

## Integration Points

### Possible Extensions
- Add retry logic with exponential backoff
- Add progress indicators for large lists
- Add output formatting (JSON, CSV, colored terminal)
- Add health check endpoints for API integration
