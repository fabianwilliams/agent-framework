"""Lab 04 – Function tools with approvals (Python scaffold).

Goals (parity with .NET Agent_Step04_UsingFunctionToolsWithApprovals):
- Require human approval before invoking selected tools
- Demonstrate how to capture approval requests and feed responses back to the agent
- Prepare a flow that can be adapted to DevUI (modal, prompt, or manual loop)
"""

from __future__ import annotations

import asyncio
import os
from typing import Annotated, Optional

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient

# TODO: Replace this placeholder once the Python approvals API is finalized.


def get_weather(
    location: Annotated[str, "The location to get the weather for."],
) -> str:
    """Placeholder weather tool to wrap with approval handling."""

    return f"The weather in {location} is cloudy with a high of 15°C."


async def request_approval(tool_name: str) -> bool:
    """Prompt the operator for approval. Replace with DevUI-friendly UX later."""

    response = input(f"Approve execution of tool '{tool_name}'? [y/N]: ").strip().lower()
    return response in {"y", "yes"}


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 04 agent.

    TODO: Wire up actual approval-required tool wrapper once available in Python SDK.
    """

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab04ApprovalsAgent",
        description="Scaffold for Lab 04 – approvals flow placeholder.",
        instructions=(
            "You are a placeholder agent for Lab 04. Update to require human approval "
            "before invoking sensitive tools once the parity implementation is ready."
        ),
        chat_client=chat_client,
        tools=[get_weather],
    )


async def main_async() -> None:
    agent = build_agent()

    print("TODO: Integrate approval handling loop similar to the .NET sample.")
    response = await agent.run("What is the weather like in Amsterdam?")
    print(response.text)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
