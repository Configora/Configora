from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class PanelUser:
    username: str
    config_url: str
    expire_at: Optional[str] = None
    traffic_used: Optional[float] = None
    traffic_limit: Optional[float] = None
    is_active: bool = True
    raw_data: Optional[Dict[str, Any]] = None


class BasePanel(ABC):
    """
    Base class for all panels.
    Every new panel (Pasargad, Marzban, ...) must inherit from this class.
    """

    name: str = "base"

    def __init__(self, base_url: str, api_token: str, **kwargs):
        self.base_url = base_url.rstrip("/")
        self.api_token = api_token
        self.extra = kwargs

    @abstractmethod
    async def create_user(
        self,
        username: str,
        traffic_gb: Optional[float] = None,
        duration_days: int = 30,
        **kwargs
    ) -> PanelUser:
        """Create a new user on the panel and return config info."""
        pass

    @abstractmethod
    async def get_user(self, username: str) -> Optional[PanelUser]:
        """Get user information from the panel."""
        pass

    @abstractmethod
    async def delete_user(self, username: str) -> bool:
        """Delete a user from the panel."""
        pass

    @abstractmethod
    async def extend_user(
        self,
        username: str,
        extra_days: int = 0,
        extra_traffic_gb: Optional[float] = None
    ) -> bool:
        """Extend user expire time or traffic."""
        pass

    async def disable_user(self, username: str) -> bool:
        """Disable a user (optional to override)."""
        return False

    async def enable_user(self, username: str) -> bool:
        """Enable a user (optional to override)."""
        return False
