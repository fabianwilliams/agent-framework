# DevUI Lab Roadmap

This document tracks the work needed to recreate our earlier .NET labs inside the Python DevUI package and to extend them with a Microsoft Graph MCP server.

## Project 1 – DevUI Sample (Python)

**Goal**: Rebuild Labs 1–5 and 9 from the .NET getting-started series inside `python/packages/devui`, exposing the flow through DevUI rather than Aspire Desktop/OpenAI traces.

**Reference material**
- .NET sources: `dotnet/samples/GettingStarted/Agents/Agent_Step0{1-5,9}_*/Program.cs`
- Current DevUI examples: `python/packages/devui/samples/*`

**Target layout**
```
samples/m365_graph_devui/
├── __init__.py                # exports `agent` and `workflow`
├── lab01_simple_agent.py      # Lab 1: single-run + streaming
├── lab02_threads.py           # Lab 2: multi-turn threads
├── lab03_tools.py             # Lab 3: function tools
├── lab04_tools_approvals.py   # Lab 4: approvals loop (human in the loop)
├── lab05_structured_output.py # Lab 5: JSON schema output
├── lab09_hosted_service.py    # Lab 9: hosted/DI flow tuned for DevUI telemetry
├── agent.py                   # Aggregates best-of labs as a DevUI entity
├── workflow.py                # Optional workflow combining mail/calendar once ready
└── .env.example               # Placeholder for model + Graph settings
```

**Python refactor guidance**
- Lab 1: translate to `ChatAgent` with `OpenAIChatClient` (default) while honoring `AZURE_OPENAI_*` when present; expose both sync and streaming runs; wire into DevUI launch entrypoint for quick smoke checks.
- Lab 2: demonstrate thread reuse by persisting an `AgentThread` equivalent (via `agent_framework` thread APIs) and surfacing conversation history in DevUI.
- Lab 3: port simple weather tool using `typing.Annotated` metadata and register via `tools=[...]`.
- Lab 4: mirror approval gating by layering a lightweight approval callback (prompting via console or DevUI input modal) instead of manual loop complexity.
- Lab 5: illustrate structured output with Pydantic model + `ResponseFormat.json_schema`; show DevUI telemetry capture while running the request.
- Lab 9: drop Aspire/OpenAI trace wiring; instead, show how to host the agent within a small FastAPI/DevUI service using dependency injection patterns available in Python (e.g., `dependency_injector` or simple factory) to launch from DevUI while keeping telemetry hooks enabled.

**Telemetry expectations**
- Use `agent_framework.devui.serve` + OTEL flags to surface traces inside DevUI’s telemetry tab.
- Document the minimal environment variables required to enable traces (e.g., `OTEL_EXPORTER_OTLP_ENDPOINT` when applicable) but default to local in-memory viewer.

**Run instructions to document**
- `python -m samples.m365_graph_devui.lab01_simple_agent`
- `python -m samples.m365_graph_devui.lab09_hosted_service`
- `.env` template now enables telemetry (`LAB09_ENABLE_OTEL=true`) and includes `GRAPH_ACCESS_TOKEN_OVERRIDE=`—call out that keeping those entries populated removes the need to export env vars during demos.
- Note the dependency on `opentelemetry-sdk` + `opentelemetry-exporter-otlp` for traces, and reference `test_graph_token.py` for token validation.

**Checklist**
- [ ] Scaffold shared utilities (model selection helper, approval prompt helper, telemetry setup).
- [ ] Port Lab 1–5 implementations with parity tests or manual validation notes.
- [ ] Re-imagine Lab 9 as a DevUI-friendly hosted sample (no Aspire/OpenAI traces).
- [ ] Update `README.md` or add `samples/m365_graph_devui/README.md` with lab walkthrough steps.
- [ ] Lab 10 workflow demonstrating multi-step orchestration powered by Lab 09 tools; document launch instructions and tracing expectations.

## Project 2 – Microsoft Graph MCP Server

**Goal**: Build an MCP server that exposes Microsoft Graph (Mail + Calendar) via Device Code delegated auth, providing DevUI-callable tools.

**Initial scope**
- Authentication: Device Code flow against Entra ID tenant (requires delegated permissions).
- Permissions: `Mail.Read`, `Mail.Send`, `Calendars.Read`, `Calendars.ReadWrite`.
- Tools: `list_messages`, `send_message`, `list_events`, `create_event` (expandable).

**Target layout**
```
samples/m365_graph_mcp/
├── __init__.py
├── server.py                  # MCP server bootstrap + tool registry for DevUI
├── auth.py                    # Device code helpers, token cache, refresh logic
├── tools/
│   ├── mail.py                # Mail endpoints
│   └── calendar.py            # Calendar endpoints
├── devui_agent.py             # Optional agent that calls MCP tools for demos
└── .env.example               # Auth + tenant config skeleton
```

**Auth + token handling requirements**
- Use MSAL for Python to request device code; expose `display_device_code()` helper that writes instructions to the console/log.
- Persist token cache to `~/.agent_framework/m365_graph/token_cache.json` (or repo-local `.cache/`) so subsequent runs reuse refresh tokens.
- Implement refresh token handling by reloading the cache before each call and serializing after MSAL acquires/refreshes tokens.
- Provide callbacks so the operator (you) can confirm completion of device code flow; once confirmed, capture the token in-memory and proceed.

**`.env` expectations**
```
GRAPH_CLIENT_ID=
GRAPH_TENANT_ID=
GRAPH_AUTHORITY=https://login.microsoftonline.com/{tenant}
GRAPH_SCOPES=Mail.Read Mail.Send Calendars.Read Calendars.ReadWrite
GRAPH_TOKEN_CACHE_PATH=.cache/m365_graph_token.json
```

**Lab tasks**
- [ ] Scaffold MCP server using Agent Framework MCP helpers or raw `mcp` SDK.
- [ ] Integrate MSAL device code flow with persistent cache + refresh tokens.
- [ ] Wrap Microsoft Graph REST calls with minimal error handling + logging for DevUI telemetry.
- [ ] Surface tool metadata (descriptions, input schemas) for DevUI discovery.
- [ ] Create `.env.example` plus documentation for populating secrets.
- [ ] Validate by invoking tools from a DevUI agent (can reuse the Project 1 agent initially).

**Open questions**
- Should the MCP server run as a subprocess launched from DevUI, or as an external service the agent connects to?
- Where should long-lived token caches live in shared dev environments?

## Shared Next Steps

- [ ] Confirm the preferred LLM provider defaults (OpenAI vs Azure OpenAI) for the labs.
- [ ] Collect any additional .NET lab nuances (special comments, expected outputs) to mirror in documentation.
- [ ] Align folder naming with repo maintainers (see `python/samples/SAMPLE_GUIDELINES.md`).
- [ ] Plan smoke tests once the labs + MCP server scaffolding are in place.
