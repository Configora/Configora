from typing import Optional
from datetime import datetime, timedelta
import logging

from pasarguard import PasarguardAPI, Tools, UserCreate, UserModify, UserStatus

from .base import BasePanel, PanelUser

logger = logging.getLogger(__name__)


class PasargadPanel(BasePanel):
    """
    PasarGuard (Pasargad) panel integration using the official pasarguard library.
    """

    name = "pasargad"

    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        verify_ssl: bool = True,
        timeout: float = 20.0,
        **kwargs
    ):
        super().__init__(base_url=base_url, api_token="", **kwargs)
        self.username = username
        self.password = password
        self.verify_ssl = verify_ssl
        self.timeout = timeout
        self._api: Optional[PasarguardAPI] = None
        self._token: Optional[str] = None

    async def _get_api(self) -> PasarguardAPI:
        if self._api is None:
            self._api = PasarguardAPI(
                base_url=self.base_url,
                verify=self.verify_ssl,
                timeout=self.timeout,
            )
        return self._api

    async def _get_token(self) -> str:
        if self._token:
            return self._token

        api = await self._get_api()
        token_data = await api.get_token(
            username=self.username,
            password=self.password,
        )
        self._token = token_data.access_token
        return self._token

    async def create_user(
        self,
        username: str,
        traffic_gb: Optional[float] = None,
        duration_days: int = 30,
        **kwargs
    ) -> PanelUser:
        api = await self._get_api()
        token = await self._get_token()

        data_limit = Tools.gb(traffic_gb) if traffic_gb is not None else 0
        expire = Tools.days(duration_days)

        user_data = UserCreate(
            username=username,
            data_limit=data_limit,
            expire=expire,
            status=UserStatus.ACTIVE,
            note=kwargs.get("note", "Created by Configora"),
        )

        # Create user in all groups (or you can specify groups later)
        user = await api.create_user_in_all_groups(
            user_data,
            token=token,
        )

        return PanelUser(
            username=user.username,
            config_url=getattr(user, "subscription_url", None) or "",
            expire_at=str(user.expire) if getattr(user, "expire", None) else None,
            traffic_limit=traffic_gb,
            is_active=True,
            raw_data=user.model_dump() if hasattr(user, "model_dump") else None,
        )

    async def get_user(self, username: str) -> Optional[PanelUser]:
        api = await self._get_api()
        token = await self._get_token()

        try:
            user = await api.get_user(username, token=token)
            if not user:
                return None

            traffic_used = None
            if getattr(user, "used_traffic", None) is not None:
                traffic_used = round(user.used_traffic / (1024 ** 3), 2)

            traffic_limit = None
            if getattr(user, "data_limit", None):
                traffic_limit = round(user.data_limit / (1024 ** 3), 2)

            return PanelUser(
                username=user.username,
                config_url=getattr(user, "subscription_url", None) or "",
                expire_at=str(user.expire) if getattr(user, "expire", None) else None,
                traffic_used=traffic_used,
                traffic_limit=traffic_limit,
                is_active=getattr(user, "status", None) == UserStatus.ACTIVE,
                raw_data=user.model_dump() if hasattr(user, "model_dump") else None,
            )
        except Exception as e:
            logger.error(f"Error getting user {username}: {e}")
            return None

    async def delete_user(self, username: str) -> bool:
        api = await self._get_api()
        token = await self._get_token()

        try:
            await api.remove_user(username, token=token)
            return True
        except Exception as e:
            logger.error(f"Error deleting user {username}: {e}")
            return False

    async def extend_user(
        self,
        username: str,
        extra_days: int = 0,
        extra_traffic_gb: Optional[float] = None
    ) -> bool:
        api = await self._get_api()
        token = await self._get_token()

        try:
            current = await api.get_user(username, token=token)
            if not current:
                return False

            modify_data = {}

            if extra_days > 0:
                current_expire = getattr(current, "expire", None)
                if current_expire:
                    # expire is usually unix timestamp
                    new_expire = int(current_expire) + (extra_days * 86400)
                else:
                    new_expire = Tools.days(extra_days)
                modify_data["expire"] = new_expire

            if extra_traffic_gb is not None:
                current_limit = getattr(current, "data_limit", 0) or 0
                modify_data["data_limit"] = current_limit + Tools.gb(extra_traffic_gb)

            if not modify_data:
                return True

            await api.modify_user(
                username=username,
                user=UserModify(**modify_data),
                token=token,
            )
            return True
        except Exception as e:
            logger.error(f"Error extending user {username}: {e}")
            return False

    async def disable_user(self, username: str) -> bool:
        api = await self._get_api()
        token = await self._get_token()

        try:
            await api.modify_user(
                username=username,
                user=UserModify(status=UserStatus.DISABLED),
                token=token,
            )
            return True
        except Exception as e:
            logger.error(f"Error disabling user {username}: {e}")
            return False

    async def enable_user(self, username: str) -> bool:
        api = await self._get_api()
        token = await self._get_token()

        try:
            await api.modify_user(
                username=username,
                user=UserModify(status=UserStatus.ACTIVE),
                token=token,
            )
            return True
        except Exception as e:
            logger.error(f"Error enabling user {username}: {e}")
            return False
