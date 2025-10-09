# Lab 09 Setup - Microsoft Graph + DevUI

Lab 09 demonstrates device code authentication with Microsoft Graph while maintaining the session open for approval.

## Prerequisites

1. **Install MSAL** (Microsoft Authentication Library):
```bash
pip install msal requests
```

2. **Create an Azure AD App Registration**:
   - Go to https://portal.azure.com
   - Navigate to Azure Active Directory → App registrations → New registration
   - Name: "Agent Framework Lab 09"
   - Supported account types: "Accounts in any organizational directory and personal Microsoft accounts"
   - Redirect URI: Leave blank (we're using device code flow)
   - Click "Register"

3. **Configure API Permissions**:
   - In your app registration, go to "API permissions"
   - Click "Add a permission" → Microsoft Graph → Delegated permissions
   - Add these permissions:
     - `Mail.Read`
     - `Calendars.Read`
   - Click "Add permissions"
   - **No admin consent needed** for delegated permissions with device code flow

4. **Get your Client ID**:
   - In Overview, copy the "Application (client) ID"

## Configuration

Copy `.env.example` to `.env` in `samples/m365_graph_devui/` (the template already sets telemetry defaults and includes a slot for the token override). The relevant section looks like:

```bash
# Microsoft Graph Configuration
GRAPH_CLIENT_ID=your-client-id-here
GRAPH_TENANT_ID=common
GRAPH_SCOPES=Mail.Read Calendars.Read
GRAPH_TOKEN_CACHE_PATH=.cache/m365_graph_token.json
GRAPH_ACCESS_TOKEN_OVERRIDE=  # optional: paste a Graph Explorer token here for demos

# Telemetry
LAB09_ENABLE_OTEL=true
```

## Running Lab 09

```bash
python -m samples.m365_graph_devui.lab09_hosted_service
```

### What Happens

1. **Authentication Flow Starts**:
   ```
   🔐 MICROSOFT GRAPH AUTHENTICATION REQUIRED
   ======================================================================

   To sign in, use a web browser to open the page https://microsoft.com/devicelogin
   and enter the code ABCD1234 to authenticate.

   📱 Steps to authenticate:
      1. Go to: https://microsoft.com/devicelogin
      2. Enter code: ABCD1234
      3. Sign in with your Microsoft account
      4. Grant the requested permissions

   ⏳ Waiting for you to complete authentication...
      (This will keep the session open until you approve)
   ```

2. **You Complete Authentication**:
   - Open https://microsoft.com/devicelogin in your browser
   - Enter the code displayed (e.g., ABCD1234)
   - Sign in with your Microsoft account
   - Review and accept the permissions

3. **Session Continues**:
   ```
   ✅ AUTHENTICATION SUCCESSFUL!
   ======================================================================

   💾 Token cached to: .cache/m365_graph_token.json

   ✅ AGENT READY
   ======================================================================
   Agent: IrieTelemetry
   Port: 8092

   Available Tools:
     ✓ get_reggae_historical_event
     ✓ list_emails

   Example Prompts:
     • 'What happened in reggae music in 1973?'
     • 'Show me my recent emails'

   🚀 Starting DevUI on http://localhost:8092
   ```

4. **DevUI Opens** - You can now interact with the agent!

## Token Options

- On first run, you'll complete device code auth and the token is cached to `.cache/m365_graph_token.json`.
- Subsequent runs reuse (and silently refresh) the cached token.
- To bypass the device code flow entirely (useful for demos or when Graph Explorer already issued a token), paste the token into `GRAPH_ACCESS_TOKEN_OVERRIDE` in your `.env`. Lab 09 picks it up automatically.
- You can test any token with `python test_graph_token.py --token <access_token>` to confirm `/me/messages` works before wiring it into DevUI.

## Testing Without Graph

If you don't configure Graph (no `GRAPH_CLIENT_ID`), Lab 09 will still work with just the reggae history tool:

```bash
python samples/m365_graph_devui/lab09_hosted_service.py
```

Output:
```
GRAPH_CLIENT_ID not set in .env file. Skipping Graph authentication.

✅ AGENT READY
Available Tools:
  ✓ get_reggae_historical_event
```

## Example Interactions

### Reggae History (Always Available)
**User**: "What happened in reggae music in 1973?"
**Agent**: Calls `get_reggae_historical_event(1973)` and returns Bob Marley info

### Email Access (Requires Graph Auth)
**User**: "Show me my recent emails"
**Agent**: Calls `list_emails(5)` and returns your 5 most recent emails

## Troubleshooting

**"MSAL not installed"**
```bash
pip install msal
```

**"Authentication failed"**
- Check your `GRAPH_CLIENT_ID` is correct
- Ensure you completed the device code flow within the timeout (15 minutes)
- Try deleting `.cache/m365_graph_token.json` and re-authenticating

**"Error 401 Unauthorized"**
- Token may be expired, delete `.cache/m365_graph_token.json`
- Ensure the API permissions were added in Azure AD
- When using `GRAPH_ACCESS_TOKEN_OVERRIDE`, validate the token with `test_graph_token.py`

**No traces in DevUI**
- Ensure `LAB09_ENABLE_OTEL=true` is set in `.env` (already true in the template).
- Install the telemetry dependencies once: `pip install opentelemetry-sdk opentelemetry-exporter-otlp`.
- After enabling, the **Traces** tab will populate once you invoke the agent.

## Architecture

```
┌─────────────────────────────┐
│   User opens Lab 09         │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Device Code Auth Started   │
│  - Display code on console  │
│  - Keep session open        │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ User completes auth in      │
│ browser (devicelogin)       │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Session receives token      │
│ - Cache to file             │
│ - Build agent with tools    │
│ - Launch DevUI              │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│   DevUI Running             │
│   - Reggae history tool     │
│   - Email listing tool      │
│   - Observability enabled   │
└─────────────────────────────┘
```

This is the key feature you wanted - **the session stays open while you approve the device code!**
