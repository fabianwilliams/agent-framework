"""Lab 10 – Microsoft 365 Productivity Workflow (Python).

Hosts a DevUI workflow that gathers email + calendar summaries via the Lab 09 tools
and produces an executive briefing.
"""

import logging
import os
from dataclasses import dataclass

from pydantic import BaseModel, Field
from agent_framework import ChatAgent, Executor, WorkflowBuilder, WorkflowContext, handler
from agent_framework.openai import OpenAIChatClient
from typing_extensions import Never

from . import lab09_hosted_service as lab09

logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------------
# Input Model
# -----------------------------------------------------------------------------


class WorkflowInput(BaseModel):
    """Input model for the Microsoft 365 productivity workflow."""
    
    user_prompt: str = Field(
        description="The user's request for summarizing Microsoft 365 data", 
        default="Summarize today's Microsoft 365 updates."
    )


# -----------------------------------------------------------------------------
# State Models (dataclasses for workflow context)
# -----------------------------------------------------------------------------


@dataclass
class InitialContext:
    """Context after initialization."""
    user_prompt: str


@dataclass
class EmailContext:
    """Context with email data."""
    user_prompt: str
    emails: str


@dataclass
class FullContext:
    """Context with all collected data."""
    user_prompt: str
    emails: str
    calendar: str


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------


def _ensure_graph_manager() -> bool:
    if lab09._graph_manager is not None:  # type: ignore[attr-defined]
        return True
    manager = lab09.setup_graph()
    if manager is not None:
        lab09._graph_manager = manager  # type: ignore[attr-defined]
        return True
    return False


def _create_summary_agent() -> ChatAgent:
    client = OpenAIChatClient(model_id=os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini"))
    return ChatAgent(
        name="M365BriefingAgent",
        description="Produces a concise Microsoft 365 productivity briefing",
        instructions=(
            "You are a chief-of-staff assistant. You will receive the user's email"
            " and calendar context for today. Produce a concise briefing in markdown"
            " with two sections: 'Emails Received Today' and 'Calendar Events Today'."
            " Highlight 3-5 noteworthy bullets per section and end with actionable"
            " follow-up suggestions."
        ),
        chat_client=client,
    )


SUMMARY_AGENT = _create_summary_agent()


# -----------------------------------------------------------------------------
# Workflow executors
# -----------------------------------------------------------------------------


class InitContextExecutor(Executor):
    """Initializes the workflow context with user input."""
    
    @handler
    async def handle_input(self, workflow_input: WorkflowInput, ctx: WorkflowContext) -> None:
        """Process the workflow input and initialize context."""
        print(f"DEBUG: init_context called with workflow_input: {workflow_input}")
        prompt = workflow_input.user_prompt or "Summarize today's Microsoft 365 updates."
        await ctx.send_message(InitialContext(user_prompt=prompt))


class CollectEmailsExecutor(Executor):
    """Collects today's emails from Microsoft Graph."""
    
    @handler
    async def handle_collect(self, context: InitialContext, ctx: WorkflowContext) -> None:
        """Collect emails and add to context."""
        if not _ensure_graph_manager():
            emails = "❌ Microsoft Graph not authenticated. Complete device code flow or set GRAPH_ACCESS_TOKEN_OVERRIDE."
        else:
            emails = lab09.get_my_emails_today()
        await ctx.send_message(EmailContext(user_prompt=context.user_prompt, emails=emails))


class CollectCalendarExecutor(Executor):
    """Collects today's calendar events from Microsoft Graph."""
    
    @handler
    async def handle_collect(self, context: EmailContext, ctx: WorkflowContext) -> None:
        """Collect calendar and add to context."""
        if not _ensure_graph_manager():
            calendar = "❌ Microsoft Graph not authenticated. Complete device code flow or set GRAPH_ACCESS_TOKEN_OVERRIDE."
        else:
            calendar = lab09.get_my_calendar_today()
        await ctx.send_message(
            FullContext(
                user_prompt=context.user_prompt,
                emails=context.emails,
                calendar=calendar
            )
        )


class BuildPromptExecutor(Executor):
    """Builds the final prompt for the summarization agent."""
    
    @handler
    async def handle_build(self, context: FullContext, ctx: WorkflowContext) -> None:
        """Build the summary prompt from collected data."""
        final_prompt = (
            f"{context.user_prompt}\n\n"
            "### Email Inbox\n"
            f"{context.emails}\n\n"
            "### Calendar\n"
            f"{context.calendar}\n\n"
            "Respond with markdown sections for emails, calendar, and a final 'Next Actions' list."
        )
        await ctx.yield_output(final_prompt)


# -----------------------------------------------------------------------------
# Workflow definition
# -----------------------------------------------------------------------------

init_context = InitContextExecutor(id="init_context")
collect_emails = CollectEmailsExecutor(id="collect_emails")
collect_calendar = CollectCalendarExecutor(id="collect_calendar")
build_prompt = BuildPromptExecutor(id="build_prompt")

workflow = (
    WorkflowBuilder()
    .set_start_executor(init_context)
    .add_edge(init_context, collect_emails)
    .add_edge(collect_emails, collect_calendar)
    .add_edge(collect_calendar, build_prompt)
    .add_edge(build_prompt, SUMMARY_AGENT)
    .build()
)


# -----------------------------------------------------------------------------
# Entrypoint
# -----------------------------------------------------------------------------


def main() -> None:
    tracing_enabled = lab09._configure_tracing_if_requested()
    _ensure_graph_manager()

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger.info("=" * 70)
    logger.info("🗂️  Lab 10 – Microsoft 365 Productivity Workflow")
    logger.info("Tracing enabled: %s", "yes" if tracing_enabled else "no")
    logger.info("=" * 70)

    from agent_framework.devui import serve

    serve(
        entities=[workflow],
        port=int(os.getenv("DEVUI_LAB10_PORT", "8094")),
        auto_open=True,
        tracing_enabled=tracing_enabled,
    )


if __name__ == "__main__":
    main()
