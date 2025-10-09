# Repository Guidelines

## Project Structure & Module Organization
- `agent_framework_devui/` holds the DevUI API server, discovery utilities, and CLI entry point.
- `samples/` contains runnable agent and workflow examples; each package must export `agent` or `workflow` in `__init__.py` for DevUI discovery.
- `frontend/` serves the React UI that talks to the Python backend; update only when coordinating with the web build pipeline.
- `tests/` groups pytest suites; mirror the source tree and keep fixtures co-located with the features they cover.
- `docs/` stores images and reference material displayed by the README.

## Build, Test, and Development Commands
- `uv pip install -e .[dev]` (or `python -m pip install -e .[dev]`) installs the package with optional test dependencies.
- `uv run devui samples/weather_agent --port 8080` launches the backend + UI against a sample directory.
- `uv run poe test` runs pytest with coverage, matching CI defaults.
- `uv run poe mypy` executes the strict type checks configured in `pyproject.toml`.
- `uv run ruff format && uv run ruff check` applies formatting and linting; CI expects a clean report.
- `python test_graph_token.py --token <access_token>` is a quick smoke test for Microsoft Graph tokens when working on Lab 09.

## Coding Style & Naming Conventions
- Python code follows PEP 8 with 4-space indentation; prefer descriptive snake_case for functions and variables, PascalCase for classes.
- Keep module names short, lowercase, and aligned with their purpose (`workflow.py`, `auth.py`).
- Use type hints everywhere—`mypy` runs in strict mode and will fail on untyped definitions.
- Limit inline comments to clarifying non-obvious intent; prefer docstrings for modules, classes, and complex methods.

## Testing Guidelines
- Write tests with `pytest`; name files `test_<feature>.py` and functions `test_<behavior>`.
- Cover both happy path and failure scenarios when adding new tools or telemetry integrations.
- Run `uv run poe test` locally before pushing; incorporate regression cases for any bug fix.
- When tracing is relevant, set `ENABLE_OTEL=true` (or `LAB09_ENABLE_OTEL=true`) and ensure `opentelemetry-sdk` + `opentelemetry-exporter-otlp` are installed so DevUI can capture traces.
- For long-running DevUI flows, consider lightweight smoke tests plus manual verification notes in PR descriptions.

## Commit & Pull Request Guidelines
- Use imperative, descriptive commit messages (e.g., `Add DevUI lab scaffolds`); group related changes in a single commit when practical.
- Reference GitHub issues in the PR description, outline critical testing steps, and attach screenshots or trace IDs when UI or telemetry changes are involved.
- Ensure PRs pass linting, typing, and tests; CI mirrors the `poe` tasks listed above.
