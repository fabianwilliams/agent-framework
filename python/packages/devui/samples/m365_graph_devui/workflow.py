"""Default workflow export for DevUI discovery.

Wraps Lab 10's Microsoft 365 productivity workflow so DevUI picks it up when
scanning the package.
"""

from .lab10_workflow import main, workflow  # noqa: F401

__all__ = ["workflow", "main"]
