"""Microsoft 365 DevUI labs package.

Exports entities so DevUI can auto-discover them when pointed at this folder.
"""

from .agent import agent  # noqa: F401
from .workflow import workflow  # noqa: F401

__all__ = ["agent", "workflow"]
