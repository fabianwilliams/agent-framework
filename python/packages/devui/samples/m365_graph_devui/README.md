# Microsoft 365 DevUI Labs (Python Scaffold)

This directory mirrors Labs 1–5 and 9 from the .NET getting-started series, refactored for the Python DevUI experience. Each module begins as a scaffold so we can iteratively port functionality while validating telemetry directly inside DevUI.

## Structure

- `lab01_simple_agent.py` – Single-run + streaming agent
- `lab02_threads.py` – Multi-turn conversation with shared threads
- `lab03_tools.py` – Function tools with `typing.Annotated`
- `lab04_tools_approvals.py` – Tool approvals (human in the loop)
- `lab05_structured_output.py` – JSON schema responses using Pydantic
- `lab09_hosted_service.py` – Hosted/DI pattern tuned for DevUI telemetry
- `agent.py` – Aggregated agent exported for DevUI discovery
- `workflow.py` – Placeholder workflow that will be expanded once the labs integrate
- `.env.example` – Environment variable template for models, telemetry, and future Graph auth

## Usage

1. Copy `.env.example` to `.env` and populate the values (at minimum `OPENAI_API_KEY`).
2. Run individual labs directly, e.g. `poetry run python -m samples.m365_graph_devui.lab01_simple_agent`.
3. Launch the DevUI pointed at this folder to view the aggregated entity:
   ```bash
   poetry run devui samples/m365_graph_devui --port 8080
   ```
4. Watch the telemetry tab within DevUI as we wire in OpenTelemetry hooks during each lab port.

## Next Steps

- Fill in each lab with the Python equivalent of its .NET counterpart.
- Replace placeholder approval logic in Lab 04 with the official Python approvals API once available.
- Expand Lab 09 with the Microsoft Graph MCP server and device code auth flow when the earlier labs are complete.
