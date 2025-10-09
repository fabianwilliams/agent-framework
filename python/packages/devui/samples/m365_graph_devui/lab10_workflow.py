"""Lab 10 – Microsoft 365 Productivity Workflow (Python).

Hosts a DevUI workflow that gathers email + calendar summaries via the Lab 09 tools
and produces an executive briefing.
"""

import logging
import os
from dataclasses import dataclass

from pydantic import BaseModel, Field
from agent_framework import ChatAgent, Case, Default, Executor, WorkflowBuilder, WorkflowContext, handler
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
    include_emails: bool = Field(
        description="Whether to include email data in the summary",
        default=True
    )
    include_calendar: bool = Field(
        description="Whether to include calendar data in the summary",
        default=True
    )


# -----------------------------------------------------------------------------
# State Models (dataclasses for workflow context)
# -----------------------------------------------------------------------------


@dataclass
class M365Context:
    """Context flowing through the workflow."""
    user_prompt: str
    include_emails: bool
    include_calendar: bool
    emails: str = ""
    calendar: str = ""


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
        print(f"DEBUG: Workflow started - emails={workflow_input.include_emails}, calendar={workflow_input.include_calendar}")
        prompt = workflow_input.user_prompt or "Summarize today's Microsoft 365 updates."
        await ctx.send_message(M365Context(
            user_prompt=prompt,
            include_emails=workflow_input.include_emails,
            include_calendar=workflow_input.include_calendar
        ))


class CollectEmailsExecutor(Executor):
    """Collects today's emails from Microsoft Graph."""
    
    def __init__(self, id: str):
        super().__init__(id=id)
        # Mark as a tool for DevUI visualization
        self.name = "Get My Emails Today"
        self.description = "Fetches today's emails from Microsoft Graph API"
    
    @handler
    async def handle_collect(self, context: M365Context, ctx: WorkflowContext) -> None:
        """Collect emails and add to context."""
        if not _ensure_graph_manager():
            context.emails = "❌ Microsoft Graph not authenticated."
        else:
            context.emails = lab09.get_my_emails_today()
        await ctx.send_message(context)


class CollectCalendarExecutor(Executor):
    """Collects today's calendar events from Microsoft Graph."""
    
    def __init__(self, id: str):
        super().__init__(id=id)
        # Mark as a tool for DevUI visualization
        self.name = "Get My Calendar Today"
        self.description = "Fetches today's calendar events from Microsoft Graph API"
    
    @handler
    async def handle_collect(self, context: M365Context, ctx: WorkflowContext) -> None:
        """Collect calendar and add to context."""
        if not _ensure_graph_manager():
            context.calendar = "❌ Microsoft Graph not authenticated."
        else:
            context.calendar = lab09.get_my_calendar_today()
        await ctx.send_message(context)


class BuildPromptExecutor(Executor):
    """Builds the final prompt for the summarization agent."""
    
    @handler
    async def handle_build(self, context: M365Context, ctx: WorkflowContext) -> None:
        """Build the summary prompt from collected data."""
        parts = [context.user_prompt, "\n"]
        
        if context.include_emails and context.emails:
            parts.extend(["\n### Email Inbox\n", context.emails])
        
        if context.include_calendar and context.calendar:
            parts.extend(["\n### Calendar\n", context.calendar])
        
        parts.append("\n\nRespond with markdown sections and a 'Next Actions' list.")
        
        final_prompt = "".join(parts)
        await ctx.yield_output(final_prompt)


# -----------------------------------------------------------------------------
# Workflow definition with conditional branching
# -----------------------------------------------------------------------------

init_context = InitContextExecutor(id="init_context")
collect_emails = CollectEmailsExecutor(id="collect_emails")
collect_calendar = CollectCalendarExecutor(id="collect_calendar")
build_prompt = BuildPromptExecutor(id="build_prompt")

workflow = (
    WorkflowBuilder()
    .set_start_executor(init_context)
    # Conditionally collect emails
    .add_switch_case_edge_group(
        init_context,
        [
            Case(condition=lambda ctx: ctx.include_emails, target=collect_emails),
            Default(target=collect_calendar)
        ]
    )
    # After emails, conditionally collect calendar
    .add_switch_case_edge_group(
        collect_emails,
        [
            Case(condition=lambda ctx: ctx.include_calendar, target=collect_calendar),
            Default(target=build_prompt)
        ]
    )
    # After calendar, always build prompt
    .add_edge(collect_calendar, build_prompt)
    # Build prompt goes to agent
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
