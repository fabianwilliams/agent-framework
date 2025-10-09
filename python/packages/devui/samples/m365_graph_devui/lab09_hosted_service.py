"""Lab 09 – DevUI hosted agent with Microsoft Graph device-code authentication.

This lab recreates the .NET dependency injection sample in Python and adds:
- Device-code authentication against Microsoft Graph using MSAL
- Token caching and silent refresh using a local cache file
- Email and calendar tools that surface telemetry inside DevUI
- Fallback Graph routing for B2B/guest mailboxes (users/{id}/... endpoints)
"""

from __future__ import annotations

import logging
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv
from requests import RequestException, Response

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient

try:  # Optional import so the file can load even if MSAL is missing.
    from msal import PublicClientApplication, SerializableTokenCache
except ImportError:  # pragma: no cover - MSAL is required at runtime for Graph.
    PublicClientApplication = None  # type: ignore
    SerializableTokenCache = None  # type: ignore


# Load environment variables from the lab folder (.env lives alongside this file)
load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

# Logging configuration
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"
DEFAULT_SCOPES = [
    "Mail.Read",
    "Mail.Send",
    "Calendars.Read",
    "Calendars.ReadWrite",
]
TOKEN_EXPIRY_BUFFER_SECONDS = 120  # Refresh two minutes before token expiry.


class GraphAuthError(RuntimeError):
    """Raised when Microsoft Graph authentication or access fails."""


@dataclass
class GraphProfile:
    """Minimal profile context used for anchor mailbox routing."""

    user_id: str
    user_principal_name: str
    mail: Optional[str]
    display_name: Optional[str]

    @property
    def anchor_mailbox(self) -> Optional[str]:
        """Return the preferred mailbox identifier for routing headers."""

        return self.mail or self.user_principal_name


def _construct_headers(token: str, profile: Optional[GraphProfile]) -> Dict[str, str]:
    headers: Dict[str, str] = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "ConsistencyLevel": "eventual",
        "Prefer": 'outlook.body-content-type="text"',
    }

    if profile and profile.anchor_mailbox:
        headers["X-AnchorMailbox"] = f"SMTP:{profile.anchor_mailbox}"
        headers["X-PREFERSERVERAFFINITY"] = "true"

    return headers


class GraphAuthManager:
    """Handles device-code authentication, token caching, and silent refresh."""

    def __init__(
        self,
        *,
        client_id: str,
        tenant_id: str,
        scopes: list[str],
        cache_path: Path,
    ) -> None:
        if PublicClientApplication is None or SerializableTokenCache is None:
            raise GraphAuthError(
                "MSAL is not installed. Run `pip install msal` to enable Microsoft Graph integration."
            )

        self.client_id = client_id
        self.tenant_id = tenant_id
        self.scopes = scopes
        self.cache_path = cache_path

        self._cache = SerializableTokenCache()
        self._load_cache()

        authority = f"https://login.microsoftonline.com/{tenant_id}"
        self._app = PublicClientApplication(
            client_id=client_id,
            authority=authority,
            token_cache=self._cache,
        )

        self._account = None  # type: ignore[assignment]
        self._token: Optional[dict[str, Any]] = None
        self._token_acquired_at: float = 0.0
        self._profile: Optional[GraphProfile] = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    @property
    def profile(self) -> Optional[GraphProfile]:
        return self._profile

    def authenticate(self) -> bool:
        """Ensure a valid access token is available, prompting the user if needed."""

        if self._acquire_token_silently():  # Cached token in MSAL store
            return True

        return self._device_code_flow()

    def ensure_token(self) -> str:
        """Return a valid access token, refreshing silently if necessary."""

        if self._token and not self._token_expired():
            return self._token["access_token"]

        if self._acquire_token_silently():
            return self._token["access_token"]  # type: ignore[index]

        raise GraphAuthError(
            "Microsoft Graph token unavailable. Restart the lab and complete device code authentication."
        )

    def invalidate(self) -> None:
        """Drop the in-memory token so the next call refreshes silently."""

        self._token = None
        self._token_acquired_at = 0.0

    def headers(self) -> Dict[str, str]:
        """Construct Graph request headers with routing hints."""

        access_token = self.ensure_token()
        return _construct_headers(access_token, self._profile)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _load_cache(self) -> None:
        if self.cache_path.exists():
            try:
                self._cache.deserialize(self.cache_path.read_text())
            except Exception as exc:  # noqa: BLE001 - warn and continue with empty cache
                logger.warning("Unable to read MSAL token cache: %s", exc)

    def _persist_cache(self) -> None:
        if self._cache.has_state_changed:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(self._cache.serialize())

    def _token_expired(self) -> bool:
        if not self._token:
            return True
        expires_in = self._token.get("expires_in")
        if not isinstance(expires_in, (int, float)):
            return True
        return (time.time() + TOKEN_EXPIRY_BUFFER_SECONDS) >= (self._token_acquired_at + expires_in)

    def _store_token(self, result: dict[str, Any]) -> None:
        if "access_token" not in result:
            raise GraphAuthError(result.get("error_description") or "Failed to obtain access token")

        self._token = result
        self._token_acquired_at = time.time()
        self._persist_cache()
        self._load_profile()

    def _acquire_token_silently(self) -> bool:
        accounts = self._app.get_accounts()
        if not accounts:
            logger.info("No cached Microsoft Graph accounts found.")
            return False

        for account in accounts:
            result = self._app.acquire_token_silent(self.scopes, account=account)
            if result and "access_token" in result:
                logger.info("✅ Using cached Microsoft Graph token for %s", account.get("username"))
                self._account = account
                self._store_token(result)
                return True

        logger.info("Cached token unavailable; device code authentication required.")
        return False

    def _device_code_flow(self) -> bool:
        flow = self._app.initiate_device_flow(scopes=self.scopes)
        if "user_code" not in flow:
            logger.error("Failed to initiate Microsoft device code flow: %s", flow)
            return False

        print("\n" + "=" * 70)
        print("🔐 MICROSOFT GRAPH AUTHENTICATION REQUIRED")
        print("=" * 70 + "\n")
        print(flow["message"])
        print("")
        print("⏳ Waiting for you to complete authentication... (session remains open)")
        print("")
        sys.stdout.flush()

        try:
            result = self._app.acquire_token_by_device_flow(flow)
        except Exception as exc:  # noqa: BLE001
            logger.error("Device code flow failed: %s", exc)
            return False

        if "access_token" not in result:
            logger.error("Authentication failed: %s", result.get("error_description") or result)
            return False

        print("\n" + "=" * 70)
        print("✅ AUTHENTICATION SUCCESSFUL!")
        print("=" * 70 + "\n")
        sys.stdout.flush()

        # Persist and hydrate profile
        self._store_token(result)
        self._persist_cache()

        # Cache now contains the account; store reference for silent refresh
        accounts = self._app.get_accounts()
        if accounts:
            self._account = accounts[0]

        return True

    def _load_profile(self) -> None:
        try:
            headers = {"Authorization": f"Bearer {self._token['access_token']}"}
            params = {"$select": "id,userPrincipalName,mail,displayName"}
            response = requests.get(
                f"{GRAPH_BASE_URL}/me",
                headers=headers,
                params=params,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            self._profile = GraphProfile(
                user_id=data.get("id", ""),
                user_principal_name=data.get("userPrincipalName", ""),
                mail=data.get("mail"),
                display_name=data.get("displayName"),
            )
            logger.info(
                "Graph profile loaded: %s (%s)",
                self._profile.display_name or self._profile.user_principal_name,
                self._profile.user_id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Unable to load Graph profile: %s", exc)
            self._profile = None


class StaticGraphTokenManager:
    """Minimal auth manager that reuses a provided access token."""

    def __init__(self, token: str) -> None:
        self._token = token
        self._profile: Optional[GraphProfile] = None
        self._hydrate_profile()

    @property
    def profile(self) -> Optional[GraphProfile]:
        return self._profile

    def authenticate(self) -> bool:
        return True

    def ensure_token(self) -> str:
        return self._token

    def invalidate(self) -> None:
        # Nothing to do; caller will provide a new token if required.
        pass

    def headers(self) -> Dict[str, str]:
        return _construct_headers(self._token, self._profile)

    def _hydrate_profile(self) -> None:
        try:
            headers = _construct_headers(self._token, None)
            resp = requests.get(
                f"{GRAPH_BASE_URL}/me",
                headers=headers,
                params={"$select": "id,userPrincipalName,mail,displayName"},
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            self._profile = GraphProfile(
                user_id=data.get("id", ""),
                user_principal_name=data.get("userPrincipalName", ""),
                mail=data.get("mail"),
                display_name=data.get("displayName"),
            )
            logger.info(
                "Static token profile loaded: %s (%s)",
                self._profile.display_name or self._profile.user_principal_name,
                self._profile.user_id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Unable to hydrate profile from static token: %s", exc)
            self._profile = None

# ----------------------------------------------------------------------
# Graph helper and tool implementations
# ----------------------------------------------------------------------

_graph_manager: Optional[Any] = None


def _telemetry_requested() -> bool:
    """Return True when the environment indicates tracing should be enabled."""

    for key in ("LAB09_ENABLE_OTEL", "ENABLE_OTEL", "DEVUI_ENABLE_OTEL"):
        value = os.getenv(key)
        if value and value.lower() in {"1", "true", "yes", "on"}:
            return True
    return False


def _configure_tracing_if_requested() -> bool:
    """Configure Agent Framework observability if tracing was requested."""

    if not _telemetry_requested():
        logger.info("OpenTelemetry tracing disabled. Set ENABLE_OTEL=true to capture traces in DevUI.")
        return False

    try:
        # Ensure downstream imports see the expected flags before they configure providers.
        os.environ.setdefault("ENABLE_OTEL", "true")
        os.environ.setdefault("ENABLE_SENSITIVE_DATA", "true")
        os.environ.setdefault("OTEL_SERVICE_NAME", "m365-devui-lab09")

        from agent_framework.observability import setup_observability

        setup_observability(enable_sensitive_data=True)
        logger.info("OpenTelemetry configured; traces will appear in the DevUI 'Traces' tab.")
    except ImportError:
        logger.warning(
            "OpenTelemetry packages not installed. Install with `pip install opentelemetry-sdk opentelemetry-exporter-otlp`."
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to initialise OpenTelemetry: %s", exc)

    return True


def _graph_get(path: str, params: Dict[str, str]) -> tuple[Optional[Response], Optional[str]]:
    """Perform a Graph GET request using the global auth manager."""

    if not _graph_manager:
        return None, "Microsoft Graph is not configured."

    try:
        headers = _graph_manager.headers()
    except GraphAuthError as exc:
        return None, str(exc)

    url = f"{GRAPH_BASE_URL}/{path.lstrip('/')}"
    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
    except RequestException as exc:
        logger.error("Graph request failed (%s): %s", path, exc)
        return None, f"Network error contacting Microsoft Graph: {exc}"

    if response.status_code == 401:
        logger.info("Graph request returned 401; attempting silent refresh")
        _graph_manager.invalidate()
        try:
            headers = _graph_manager.headers()
        except GraphAuthError as exc:
            return None, str(exc)
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
        except RequestException as exc:
            logger.error("Graph retry failed (%s): %s", path, exc)
            return None, f"Network error contacting Microsoft Graph: {exc}"

    return response, None


def _fallback_graph_get(original_params: Dict[str, str], endpoint: str) -> Optional[Response]:
    if not _graph_manager or not _graph_manager.profile:
        return None

    identifier = _graph_manager.profile.user_id or _graph_manager.profile.user_principal_name
    if not identifier:
        return None

    path = f"users/{identifier}/{endpoint.lstrip('/')}"
    response, error = _graph_get(path, original_params)
    if error:
        logger.error("Fallback Graph call failed (%s): %s", path, error)
        return None

    logger.info("Fallback Graph call succeeded for %s", path)
    return response


def get_my_emails_today() -> str:
    """Tool: List emails received today."""

    if not _graph_manager:
        return "❌ Microsoft Graph is not configured."

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    params = {
        "$filter": f"receivedDateTime ge {today}T00:00:00Z",
        "$orderby": "receivedDateTime desc",
        "$select": "subject,from,receivedDateTime,bodyPreview",
        "$top": "20",
    }

    response, error = _graph_get("me/messages", params)
    if error:
        return f"❌ {error}"

    result = _process_email_response(response, params, today)
    if result:
        return result

    return (
        "❌ Unable to access your mailbox via Microsoft Graph. "
        "Verify that the signed-in account has an Exchange Online mailbox."
    )


def _process_email_response(response: Optional[Response], params: Dict[str, str], today: str) -> Optional[str]:
    if response is None:
        return None

    if response.status_code == 200:
        messages = response.json().get("value", [])
        if not messages:
            return f"📧 No emails received today ({today})."

        lines = [f"📧 Emails received today ({today}) - {len(messages)} total:\n"]
        for index, message in enumerate(messages, start=1):
            from_entry = message.get("from", {}).get("emailAddress", {})
            from_name = from_entry.get("name", "Unknown")
            from_address = from_entry.get("address", "Unknown")
            subject = message.get("subject", "(No subject)")
            received = message.get("receivedDateTime", "Unknown")
            preview = message.get("bodyPreview") or ""
            preview = preview[:120] + ("..." if len(preview) > 120 else "")

            lines.append(f"{index}. From: {from_name} <{from_address}>")
            lines.append(f"   Subject: {subject}")
            lines.append(f"   Received: {received}")
            if preview:
                lines.append(f"   Preview: {preview}")
            lines.append("")

        return "\n".join(lines)

    # Attempt fallback for mailbox routing issues
    error_code = _extract_error_code(response)
    if error_code == "MailboxNotEnabledForRESTAPI":
        logger.warning("MailboxNotEnabledForRESTAPI returned; attempting fallback via users/{id}/messages")
        fallback = _fallback_graph_get(params, "messages")
        if fallback and fallback.status_code == 200:
            return _process_email_response(fallback, params, today)

    logger.error("Graph email call failed (%s): %s", response.status_code, response.text)
    return None


def get_my_calendar_today() -> str:
    """Tool: List today's calendar events."""

    if not _graph_manager:
        return "❌ Microsoft Graph is not configured."

    now = datetime.now(timezone.utc)
    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)

    params = {
        "startDateTime": start_of_day.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "endDateTime": end_of_day.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "$orderby": "start/dateTime",
        "$select": "subject,start,end,organizer,location",
    }

    response, error = _graph_get("me/calendarView", params)
    if error:
        return f"❌ {error}"

    result = _process_calendar_response(response, params, start_of_day)
    if result:
        return result

    return (
        "❌ Unable to access your calendar via Microsoft Graph. "
        "Confirm that the account has an active Exchange Online mailbox."
    )


def _process_calendar_response(
    response: Optional[Response],
    params: Dict[str, str],
    start_of_day: datetime,
) -> Optional[str]:
    if response is None:
        return None

    if response.status_code == 200:
        events = response.json().get("value", [])
        if not events:
            return f"📅 No calendar events for today ({start_of_day.strftime('%Y-%m-%d')})."

        lines = [
            f"📅 Calendar events for today ({start_of_day.strftime('%Y-%m-%d')}) - {len(events)} total:\n"
        ]
        for index, event in enumerate(events, start=1):
            subject = event.get("subject", "(No subject)")
            organizer = event.get("organizer", {}).get("emailAddress", {}).get("name", "Unknown")
            location = event.get("location", {}).get("displayName", "No location")
            start_time = _format_time(event.get("start", {}).get("dateTime"))
            end_time = _format_time(event.get("end", {}).get("dateTime"))

            lines.append(f"{index}. {subject}")
            lines.append(f"   Time: {start_time} – {end_time}")
            lines.append(f"   Organizer: {organizer}")
            lines.append(f"   Location: {location}")
            lines.append("")

        return "\n".join(lines)

    error_code = _extract_error_code(response)
    if error_code == "MailboxNotEnabledForRESTAPI":
        logger.warning("Calendar call returned MailboxNotEnabledForRESTAPI; attempting fallback")
        fallback = _fallback_graph_get(params, "calendarView")
        if fallback and fallback.status_code == 200:
            return _process_calendar_response(fallback, params, start_of_day)

    logger.error("Graph calendar call failed (%s): %s", response.status_code, response.text)
    return None


def _extract_error_code(response: Response) -> Optional[str]:
    try:
        data = response.json()
    except ValueError:
        return None
    return data.get("error", {}).get("code")


def _format_time(raw: Optional[str]) -> str:
    if not raw:
        return "Unknown"
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.strftime("%I:%M %p")
    except ValueError:
        return raw


# ----------------------------------------------------------------------
# Agent construction & DevUI hosting
# ----------------------------------------------------------------------


def build_agent(
    *,
    model_id: Optional[str] = None,
    include_graph_tools: bool = False,
) -> ChatAgent:
    """Create the Lab 09 agent, optionally wiring Microsoft Graph tools."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)

    tools: List[Any] = []
    if include_graph_tools and _graph_manager:
        tools = [get_my_emails_today, get_my_calendar_today]
        instructions = (
            "You are a Microsoft 365 productivity assistant. "
            "Use the tools to summarize the user's inbox and calendar for today."
        )
    else:
        instructions = (
            "You are a Microsoft 365 productivity assistant, but Microsoft Graph is not configured. "
            "Explain how to complete device-code authentication so you can access emails and calendar information."
        )

    agent = ChatAgent(
        name="M365ProductivityAgent",
        description="Checks email and calendar data using Microsoft Graph.",
        instructions=instructions,
        chat_client=chat_client,
        tools=tools or None,
    )

    # Stash tools on the agent so we can inspect/log without relying on internal attributes.
    setattr(agent, "_lab_tools", tools)
    return agent


def setup_graph() -> Optional[Any]:
    override_token = os.getenv("GRAPH_ACCESS_TOKEN_OVERRIDE")
    if override_token:
        logger.info("Using GRAPH_ACCESS_TOKEN_OVERRIDE for Microsoft Graph calls.")
        manager = StaticGraphTokenManager(override_token)
        return manager

    client_id = os.getenv("GRAPH_CLIENT_ID")
    if not client_id:
        logger.info("GRAPH_CLIENT_ID not set; Microsoft Graph tools disabled.")
        return None

    tenant_id = os.getenv("GRAPH_TENANT_ID", "common")
    scopes = os.getenv("GRAPH_SCOPES")
    scope_list = scopes.split() if scopes else DEFAULT_SCOPES
    cache_path = Path(os.getenv("GRAPH_TOKEN_CACHE_PATH", ".cache/m365_graph_token.json"))

    try:
        manager = GraphAuthManager(
            client_id=client_id,
            tenant_id=tenant_id,
            scopes=scope_list,
            cache_path=cache_path,
        )
    except GraphAuthError as exc:
        logger.warning("Graph authentication setup failed: %s", exc)
        return None

    if manager.authenticate():
        logger.info("Microsoft Graph authentication completed.")
        return manager

    logger.warning("Microsoft Graph authentication skipped; tools will be disabled.")
    return None


def main() -> None:
    global _graph_manager

    tracing_enabled = _configure_tracing_if_requested()

    # Import DevUI after tracing env vars are configured so the executor picks them up.
    from agent_framework.devui import serve

    # Initialize Microsoft Graph if configured
    _graph_manager = setup_graph()
    include_graph_tools = _graph_manager is not None

    # Build DevUI agent
    agent = build_agent(include_graph_tools=include_graph_tools)

    logger.info("=" * 70)
    logger.info("✅ AGENT READY")
    logger.info("Agent: %s", agent.name)
    logger.info("Graph tools enabled: %s", "yes" if include_graph_tools else "no")
    tool_names = [getattr(t, "__name__", str(t)) for t in getattr(agent, "_lab_tools", [])]
    logger.info("Available tools: %s", tool_names or ["(none)"])
    logger.info("Tracing enabled: %s", "yes" if tracing_enabled else "no")
    logger.info("=" * 70 + "\n")

    port = int(os.getenv("DEVUI_LAB09_PORT", "8092"))
    logger.info("🚀 Starting DevUI on http://localhost:%s", port)

    serve(entities=[agent], port=port, auto_open=True, tracing_enabled=tracing_enabled)


if __name__ == "__main__":
    main()
