"""Our own persistent context memory. No third-party service, no API key."""
from .context import recall, record

__all__ = ["recall", "record"]
