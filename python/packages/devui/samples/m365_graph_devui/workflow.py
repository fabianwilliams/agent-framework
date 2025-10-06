"""Placeholder workflow for the Microsoft 365 DevUI labs.

This will be replaced with the combined workflow once the individual labs are
ported. For now it simply routes directly to the aggregated agent so DevUI can
discover a workflow entity.
"""

import logging
import os

from agent_framework import WorkflowBuilder

from .agent import agent as lab_agent


workflow = WorkflowBuilder().set_start_executor(lab_agent).build()


def main() -> None:
    """Launch the placeholder workflow via DevUI."""

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger(__name__).info(
        "Starting placeholder workflow for Microsoft 365 DevUI labs."
    )
    serve(
        entities=[workflow],
        port=int(os.getenv("DEVUI_WORKFLOW_PORT", "8091")),
        auto_open=True,
    )


if __name__ == "__main__":
    main()
