# Lab 09 – DevUI Hosted Agent with Microsoft Graph

This lab mirrors the .NET dependency-injection sample in Python. It hosts the `M365ProductivityAgent` inside DevUI so we can:

- Authenticate against Microsoft Graph using the device-code flow (or a pre-issued access token).
- Call tools that summarize today's inbox and calendar.
- Observe the run inside DevUI, including the *Traces* tab when OpenTelemetry is enabled.

## Run Modes

### Standard flow (device code authentication)
```bash
python -m samples.m365_graph_devui.lab09_hosted_service
```
You will be prompted with a device-code login. After approval the token is cached to `.cache/m365_graph_token.json` for reuse.

### Token override (skip device code)
Edit `.env` and paste the token into `GRAPH_ACCESS_TOKEN_OVERRIDE=`. Once saved, every run reuses that token—ideal for demos or when Graph Explorer already proved the mailbox works. (Use `python test_graph_token.py --token <token>` to verify it ahead of time.)

### Enable traces
```bash
```bash
pip install opentelemetry-sdk opentelemetry-exporter-otlp
python -m samples.m365_graph_devui.lab09_hosted_service
```
`LAB09_ENABLE_OTEL=true` is already present in `.env.example`, so keeping it in your `.env` ensures traces always appear in DevUI after the first invocation.

## DevUI Experience

Once running, DevUI opens on http://localhost:8092 and shows:

- **Events tab** – real-time streaming responses and tool completions.
- **Tools tab** – detailed payloads from `get_my_emails_today` and `get_my_calendar_today`.
- **Traces tab** – visible when telemetry is enabled, showing agent/tool spans and latency.

Example prompts:
- “Show me my emails from today.”
- “What meetings are on my calendar this afternoon?”
- “Summarize my inbox and calendar for today.”

## Key Environment Variables

- `GRAPH_CLIENT_ID`, `GRAPH_TENANT_ID`, `GRAPH_SCOPES`, `GRAPH_TOKEN_CACHE_PATH`
- `GRAPH_ACCESS_TOKEN_OVERRIDE` – optional shortcut for a pre-issued token
- `LAB09_ENABLE_OTEL` / `ENABLE_OTEL` – enable traces in DevUI
- `DEVUI_LAB09_PORT` – override the default 8092 port

## Troubleshooting

- **MailboxNotEnabledForRESTAPI** – confirm you authenticated with the mailbox that has Exchange Online. Using `GRAPH_ACCESS_TOKEN_OVERRIDE` with the token from Graph Explorer quickly validates the account.
- **No traces in DevUI** – ensure `LAB09_ENABLE_OTEL=true` and that `opentelemetry-sdk` + `opentelemetry-exporter-otlp` are installed; rerun the lab after setting the env var.
- **Token expired** – delete `.cache/m365_graph_token.json` or provide a fresh value via `GRAPH_ACCESS_TOKEN_OVERRIDE`.

This setup keeps parity with our .NET lab while giving us Python + DevUI visibility into the tool chain and telemetry.
