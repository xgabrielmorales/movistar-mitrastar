from ipaddress import IPv4Address, IPv4Interface

from router.common.schemas import DeviceMacAddress, RouterModel


class StaticLease(RouterModel):
    position: int
    mac: DeviceMacAddress
    ip: IPv4Address
    active: bool


class StaticLeaseRequest(RouterModel):
    mac: DeviceMacAddress
    ip: IPv4Address
    active: bool = True


class LanNetwork(RouterModel):
    router: IPv4Interface

    def accepts(
        self,
        ip: IPv4Address,
    ) -> bool:
        network = self.router.network
        return ip in network and ip not in {self.router.ip, network.network_address, network.broadcast_address}
