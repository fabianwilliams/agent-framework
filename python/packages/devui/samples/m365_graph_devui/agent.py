"""Aggregated DevUI agent entrypoint for the M365 labs.

This agent will eventually expose the combined lab scenarios once the per-lab
modules are implemented. For now it provides a simple placeholder agent so
DevUI discovery succeeds while we scaffold the individual labs.
"""

import os
from typing import Optional

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient


def _resolve_model_id() -> str:
    """Pick an OpenAI model id, defaulting to gpt-4o-mini for parity with .NET labs."""

    return os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")


def _build_chat_client() -> OpenAIChatClient:
    """Create the chat client used by the aggregated DevUI agent."""

    return OpenAIChatClient(model_id=_resolve_model_id())


def build_agent(*, name: Optional[str] = None) -> ChatAgent:
    """Create the DevUI agent that will act as the lab launch point."""

    agent_name = name or "M365DevUILabs"
    return ChatAgent(
        name=agent_name,
        description=(
            "Placeholder agent for the Microsoft 365 DevUI labs. "
            "Replace instructions and tooling as each lab is ported."
        ),
        instructions=(
            "You are a placeholder assistant for the Microsoft 365 DevUI labs. "
            "Once the labs are ported from .NET, update this agent to expose the "
            "combined experience. For now, acknowledge user requests and inform "
            "them that the detailed lab logic is under construction."
        ),
        chat_client=_build_chat_client(),
        tools=[],
    )


# Exported instance for DevUI discovery
agent = build_agent()


def main() -> None:
    """Launch the placeholder agent via DevUI for manual smoke testing."""

    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    serve(entities=[agent], port=int(os.getenv("DEVUI_PORT", "8090")), auto_open=True)


if __name__ == "__main__":
    main()
