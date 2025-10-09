"""Lab 04 – Tool Call Agent (Python scaffold).

Goals:
- Register Python callables as tools using function decorators
- Demonstrate how agents can call tools during conversations
- Show tool execution and result handling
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


def get_parish_info(
    parish_name: Annotated[str, "The name of the Jamaican parish to get information about."],
) -> str:
    """Get information about a specific Jamaican parish.

    Jamaica is divided into 14 parishes. This function returns basic information
    about the requested parish.
    """

    parishes = {
        "kingston": "Kingston is the capital and largest city of Jamaica. It's the cultural and economic heart of the island.",
        "st. andrew": "St. Andrew is the second-most populous parish and surrounds Kingston. Together they form the Kingston Metropolitan Area.",
        "st. thomas": "St. Thomas is located in the eastern part of Jamaica, known for its beautiful beaches and the Morant Bay Rebellion.",
        "portland": "Portland is known for its lush vegetation, waterfalls including the famous Somerset Falls, and the town of Port Antonio.",
        "st. mary": "St. Mary is located on the north coast, known for beautiful beaches, Ocho Rios is a major tourist destination.",
        "st. ann": "St. Ann is the largest parish and birthplace of Bob Marley and Marcus Garvey. Home to Dunn's River Falls.",
        "trelawny": "Trelawny is known for its Georgian architecture in Falmouth and as the birthplace of Usain Bolt.",
        "st. james": "St. James is home to Montego Bay, Jamaica's second-largest city and a major tourist destination.",
        "hanover": "Hanover is the second-smallest parish, known for its beaches and the historic Lucea Harbour.",
        "westmoreland": "Westmoreland is located in the west, known for Negril's seven-mile beach and beautiful sunsets.",
        "st. elizabeth": "St. Elizabeth is known as the 'bread basket' of Jamaica due to its agricultural productivity.",
        "manchester": "Manchester is located in the central highlands, with Mandeville as its capital, known for its cool climate.",
        "clarendon": "Clarendon is the third-largest parish, known for May Pen and its agricultural production.",
        "st. catherine": "St. Catherine is the largest parish by population, home to Spanish Town, Jamaica's former capital.",
    }

    parish_lower = parish_name.lower()
    return parishes.get(parish_lower, f"Information about {parish_name} parish not found. Please check the parish name.")


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 04 tool call agent."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="GeographyExpert",
        instructions="You are an expert on Jamaican geography and history. Use available tools when needed.",
        chat_client=chat_client,
        tools=[get_parish_info],
    )


async def main_async() -> None:
    agent = build_agent()

    # Test tool calling
    response = await agent.run("Tell me about St. Ann parish in Jamaica.")
    print(response.text)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
