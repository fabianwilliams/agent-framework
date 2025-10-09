"""Lab 05 – Tool Call with Human-in-the-Loop (HITL) Approvals (Python scaffold).

Goals:
- Demonstrate tool calls that require human approval before execution
- Show approval request/response flow
- Implement user confirmation for sensitive operations

Note: This lab demonstrates the concept of HITL approvals using a simplified implementation.
The Python Agent Framework handles approvals differently than .NET - it uses tool_choice
and streaming responses to manage approval flows in production scenarios.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Annotated, Optional

from dotenv import load_dotenv

load_dotenv((Path(__file__).resolve().parent / '.env'), override=True)

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient


def get_weather(
    location: Annotated[str, "The location to get the weather for."],
) -> str:
    """Get weather information for a location.

    This is a placeholder that simulates a weather API call.
    In a real scenario, this might call an external weather service.
    """
    return f"The weather in {location} is sunny with a temperature of 25°C."


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 05 agent demonstrating HITL approval concept."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)

    return ChatAgent(
        name="WeatherAssistant",
        instructions="You are a helpful assistant.",
        chat_client=chat_client,
        tools=[get_weather],
    )


async def main_async() -> None:
    """Demonstrate a manual approval flow for tool calls.

    In the .NET version, this uses FunctionApprovalRequestContent and
    FunctionApprovalResponseContent. The Python equivalent uses streaming
    responses and manual intervention at the tool call stage.
    """
    agent = build_agent()

    print("=== Human-in-the-Loop Tool Approval Demo ===\n")
    print("Question: What's the weather in Kingston, Jamaica?\n")

    # In a production HITL system, you would:
    # 1. Use run_stream to get tool call requests
    # 2. Pause and ask for approval before executing
    # 3. Continue or cancel based on user input

    # For this demo, we'll simulate the approval flow
    print("🔔 Simulating approval request...")
    print("   Tool: get_weather")
    print("   Arguments: {location: 'Kingston, Jamaica'}")

    user_input = input("\nApprove tool execution? (y/n): ").strip().lower()

    if user_input.startswith("y"):
        print("✅ Approved. Executing tool...\n")
        response = await agent.run("What's the weather in Kingston, Jamaica?")
        print(f"Final Response: {response.text}")
    else:
        print("🚫 Tool call denied. Skipping execution.\n")
        print("Final Response: The weather check was not approved.")


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
