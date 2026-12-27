from ipaddress import IPv4Address

from router.common.schemas import RouterModel


class DmzConfig(RouterModel):
    host: IPv4Address | None

    @property
    def enabled(self) -> bool:
        return self.host is not None
