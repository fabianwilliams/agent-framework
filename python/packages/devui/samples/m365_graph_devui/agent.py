"""Aggregated DevUI agent entrypoint for the M365 labs.

This exports the Lab 09 IrieTelemetry agent for DevUI discovery.
"""

from .lab09_hosted_service import build_agent

# Exported instance for DevUI discovery - using Lab 09's observability agent
agent = build_agent()


def main() -> None:
    """Launch the placeholder agent via DevUI for manual smoke testing."""

    import logging

    from agent_framework.devui import serve

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    serve(entities=[agent], port=int(os.getenv("DEVUI_PORT", "8090")), auto_open=True)


if __name__ == "__main__":
    main()
