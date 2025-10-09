"""Quick Graph API smoke test using a supplied access token.

Usage:
    python test_graph_token.py --token <ACCESS_TOKEN>
    python test_graph_token.py  # reads GRAPH_TEST_TOKEN from environment

The script prints the first few messages from the signed-in mailbox and reports
any error responses it receives from Microsoft Graph.
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from typing import Dict, Optional

import requests

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"


def build_headers(token: str, anchor_mailbox: Optional[str] = None) -> Dict[str, str]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "ConsistencyLevel": "eventual",
        "Prefer": 'outlook.body-content-type="text"',
    }
    if anchor_mailbox:
        headers["X-AnchorMailbox"] = f"SMTP:{anchor_mailbox}"
        headers["X-PREFERSERVERAFFINITY"] = "true"
    return headers


def fetch_profile(token: str) -> Optional[dict]:
    headers = build_headers(token)
    resp = requests.get(
        f"{GRAPH_BASE_URL}/me",
        headers=headers,
        params={"$select": "id,userPrincipalName,mail,displayName"},
        timeout=30,
    )
    if resp.status_code == 200:
        return resp.json()
    print("[profile]", resp.status_code, resp.text)
    return None


def fetch_messages(token: str, anchor_mailbox: Optional[str]) -> requests.Response:
    headers = build_headers(token, anchor_mailbox)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    params = {
        "$filter": f"receivedDateTime ge {today}T00:00:00Z",
        "$select": "subject,from,receivedDateTime,bodyPreview",
        "$orderby": "receivedDateTime desc",
        "$top": "5",
    }
    return requests.get(
        f"{GRAPH_BASE_URL}/me/messages",
        headers=headers,
        params=params,
        timeout=30,
    )


def fetch_messages_fallback(token: str, user_id: str, anchor_mailbox: Optional[str]) -> requests.Response:
    headers = build_headers(token, anchor_mailbox)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    params = {
        "$filter": f"receivedDateTime ge {today}T00:00:00Z",
        "$select": "subject,from,receivedDateTime,bodyPreview",
        "$orderby": "receivedDateTime desc",
        "$top": "5",
    }
    return requests.get(
        f"{GRAPH_BASE_URL}/users/{user_id}/messages",
        headers=headers,
        params=params,
        timeout=30,
    )


def pretty_print_messages(resp: requests.Response) -> None:
    data = resp.json()
    messages = data.get("value", [])
    if not messages:
        print("No messages returned.")
        return

    for idx, msg in enumerate(messages, start=1):
        from_entry = msg.get("from", {}).get("emailAddress", {})
        print(f"{idx}. {from_entry.get('name')} <{from_entry.get('address')}> | {msg.get('subject')}")
        print(f"   received: {msg.get('receivedDateTime')}")
        preview = msg.get("bodyPreview", "")
        if preview:
            preview = preview.replace("\n", " ")
            print(f"   preview: {preview[:120]}{'...' if len(preview) > 120 else ''}")
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Test Microsoft Graph mailbox access with a provided token")
    parser.add_argument("--token", help="Access token to use (falls back to GRAPH_TEST_TOKEN env var)")
    args = parser.parse_args()

    token = args.token or os.getenv("GRAPH_TEST_TOKEN")
    if not token:
        raise SystemExit("Provide --token or set GRAPH_TEST_TOKEN in your environment")

    profile = fetch_profile(token)
    anchor = None
    user_id = None
    if profile:
        anchor = profile.get("mail") or profile.get("userPrincipalName")
        user_id = profile.get("id")
        print("Profile:", profile)

    print("\n=== Primary request: /me/messages ===")
    resp = fetch_messages(token, anchor)
    print(resp.status_code)
    if resp.status_code == 200:
        pretty_print_messages(resp)
        return
    print(resp.text)

    if user_id:
        print("\n=== Fallback request: /users/{id}/messages ===")
        fallback = fetch_messages_fallback(token, user_id, anchor)
        print(fallback.status_code)
        print(fallback.text if fallback.status_code != 200 else "OK")
        if fallback.status_code == 200:
            pretty_print_messages(fallback)


if __name__ == "__main__":
    main()
