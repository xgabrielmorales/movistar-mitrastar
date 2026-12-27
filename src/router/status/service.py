from dataclasses import dataclass

from router.common.gateway import RouterGateway
from router.common.html import ElementTexts
from router.status.constants import LAN_PORTS, STATUS_PATH
from router.status.schemas import LanPortStatus, RouterStatus


@dataclass(
    frozen=True,
)
class StatusService:
    gateway: RouterGateway

    def get(self) -> RouterStatus:
        texts = ElementTexts(
            page=self.gateway.get_page(
                path=STATUS_PATH,
            ),
        ).texts

        def text(
            element_id: str,
        ) -> str:
            return texts.get(f"{element_id}_Value", "")

        return RouterStatus(
            model=texts.get("ModelName_Value_ConnectionStatus", ""),
            firmware=texts.get("MLG_FirmwareVersion_Value_ConnectionStatus", ""),
            mac=texts.get("MACAddressColon_Value_ConnectionStatus", ""),
            uptime=(
                f"{text(element_id='MLG_Status_SysUpTime_Days')}d "
                f"{text(element_id='MLG_Status_SysUpTime_Hours')}h "
                f"{text(element_id='MLG_Status_SysUpTime_Minutes')}m"
            ),
            router_time=text(
                element_id="MLG_Current_Time_Date",
            ),
            cpu_usage=text(
                element_id="MLG_Home_CPU",
            ),
            memory_usage=text(
                element_id="MLG_Home_MemUsage",
            ),
            wan_encapsulation=text(
                element_id="MLG_Home_Encap0",
            ),
            wan_ip=text(
                element_id="MLG_IP_Address20",
            ),
            wan_gateway=text(
                element_id="MLG_Default_Gateway0",
            ),
            wan_primary_dns=text(
                element_id="MLG_Primary_DNS0",
            ),
            wan_secondary_dns=text(
                element_id="MLG_Second_DNS0",
            ),
            pppoe_uptime=text(
                element_id="MLG_PPPoE_UpTime",
            ),
            lan_ip=text(
                element_id="MLG_IP_Address",
            ),
            lan_netmask=text(
                element_id="MLG_IP_Subnet_Mask2",
            ),
            firewall=text(
                element_id="MLG_Home_Firewall",
            ),
            lan_ports=[
                LanPortStatus(
                    port=port,
                    status=text(
                        element_id=f"MLG_Home_LAN{port}_Status",
                    ),
                    rate=text(
                        element_id=f"MLG_Home_LAN{port}_Rate",
                    ),
                )
                for port in LAN_PORTS
            ],
        )
