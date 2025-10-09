# Microsoft 365 DevUI Labs (Python Scaffold)

This directory mirrors Labs 1–5 and 9 from the .NET getting-started series, refactored for the Python DevUI experience. Each module begins as a scaffold so we can iteratively port functionality while validating telemetry directly inside DevUI.

> **📊 NEW: [Visual DevUI Walkthrough Guide](./DEVUI_WALKTHROUGH.md)**  
> Complete journey from Lab 9 (ChatAgent with tools) to Lab 10 (conditional workflows) with screenshots showing Events, Traces, Tools tabs, common challenges, and debugging strategies.

## Structure

- `lab01_simple_agent.py` – Single-run + streaming agent
- `lab02_threads.py` – Multi-turn conversation with shared threads
- `lab03_tools.py` – Function tools with `typing.Annotated`
- `lab04_tools_approvals.py` – Tool approvals (human in the loop)
- `lab05_structured_output.py` – JSON schema responses using Pydantic
- `lab09_hosted_service.py` – Hosted/DI pattern tuned for DevUI telemetry
- `lab10_workflow.py` – Multi-step DevUI workflow that orchestrates email + calendar tools
- `agent.py` – Aggregated agent exported for DevUI discovery
- `workflow.py` – Placeholder workflow that will be expanded once the labs integrate
- `.env.example` – Environment variable template for models, telemetry, and future Graph auth

## Usage

1. Copy `.env.example` to `.env` and populate the values (at minimum `OPENAI_API_KEY`). The template already enables tracing (`LAB09_ENABLE_OTEL=true`) and provides a `GRAPH_ACCESS_TOKEN_OVERRIDE=` slot—paste your demo token there once and it will be picked up automatically on every run.
2. Run individual labs directly, e.g.
   ```bash
   python -m samples.m365_graph_devui.lab01_simple_agent
   ```
3. Launch DevUI against this folder to view the aggregated entity:
   ```bash
   python -m samples.m365_graph_devui.lab09_hosted_service
   ```
   Telemetry appears in the **Traces** tab once `opentelemetry-sdk` + `opentelemetry-exporter-otlp` are installed (the `.env` flag enables it automatically).
4. To explore the workflow canvas, run:
   ```bash
   python -m samples.m365_graph_devui.lab10_workflow
   ```
   DevUI will display the Lab 10 workflow beside the agent, and traces will include the workflow spans.
5. You can capture real inbox/calendar data either by completing the device code flow when prompted or by relying on the token you placed in `GRAPH_ACCESS_TOKEN_OVERRIDE`.

### Troubleshooting tokens

Use `python test_graph_token.py --token <access_token>` to verify a token can reach `/me/messages`. The script prints response status and the first few results so you can compare behaviour with DevUI.

## Next Steps

- Fill in each lab with the Python equivalent of its .NET counterpart.
- Replace placeholder approval logic in Lab 04 with the official Python approvals API once available.
- Expand Lab 09 with the Microsoft Graph MCP server and device code auth flow when the earlier labs are complete.
