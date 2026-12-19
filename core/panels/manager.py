from typing import Dict, Optional
from .base import BasePanel


class PanelManager:
    """
    Manages all registered panels.
    You can register multiple panels and get them by name.
    """

    def __init__(self):
        self._panels: Dict[str, BasePanel] = {}

    def register(self, panel: BasePanel) -> None:
        self._panels[panel.name] = panel

    def get(self, name: str) -> Optional[BasePanel]:
        return self._panels.get(name)

    def all(self) -> Dict[str, BasePanel]:
        return self._panels.copy()

    def names(self) -> list[str]:
        return list(self._panels.keys())


# Global instance
panel_manager = PanelManager()
