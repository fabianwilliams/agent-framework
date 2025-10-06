"""Lab 05 – Structured output via JSON schema (Python scaffold).

Goals (parity with .NET Agent_Step05_StructuredOutput):
- Request structured JSON output based on a Pydantic model
- Demonstrate both single-run and streaming assembly flow
- Capture telemetry so DevUI can display the run in Otel traces later
"""

from __future__ import annotations

import asyncio
import os
from typing import Optional

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from pydantic import BaseModel


class PersonInfo(BaseModel):
    """Structure describing the expected assistant response."""

    name: str
    age: int
    occupation: str


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 05 agent configured for JSON schema responses."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab05StructuredOutputAgent",
        description="Scaffold for Lab 05 – structured JSON output demo.",
        instructions=(
            "Extract structured information about people, returning JSON that matches "
            "the PersonInfo schema. Update to mirror the .NET sample prompts."
        ),
        chat_client=chat_client,
        response_format=PersonInfo,
    )


async def main_async() -> None:
    agent = build_agent()
    response = await agent.run(
        "Please provide information about John Smith, who is a 35-year-old software engineer."
    )
    person = PersonInfo.model_validate_json(response.text)
    print(person.model_dump_json(indent=2))

    # TODO: Add streaming assembly similar to the .NET sample.


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
