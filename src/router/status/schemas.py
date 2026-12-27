from router.common.schemas import MacAddress, RouterModel


class LanPortStatus(RouterModel):
    port: int
    status: str
    rate: str


class RouterStatus(RouterModel):
    model: str
    firmware: str
    mac: MacAddress
    uptime: str
    router_time: str
    cpu_usage: str
    memory_usage: str
    wan_encapsulation: str
    wan_ip: str
    wan_gateway: str
    wan_primary_dns: str
    wan_secondary_dns: str
    pppoe_uptime: str
    lan_ip: str
    lan_netmask: str
    firewall: str
    lan_ports: list[LanPortStatus]
