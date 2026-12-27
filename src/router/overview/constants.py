from ipaddress import IPv4Network

LAN_SETUP_PATH = "/cgi-bin/lanSetup.cgi"
UPNP_PATH = "/cgi-bin/upnp.cgi"
UPNP_MAPPINGS_PATH = "/cgi-bin/current_upnp_table.cgi"
FIREWALL_PATH = "/cgi-bin/TELFirewall_general.cgi"
DOS_PROTECTION_PATH = "/cgi-bin/TELFirewall_DoS.cgi"
NAT_PATH = "/cgi-bin/NAT_General.cgi"
SIP_ALG_PATH = "/cgi-bin/SIP_ALG.cgi"
UPNP_COLUMNS = 5
CARRIER_NAT_NETWORK = IPv4Network(
    address="100.64.0.0/10",
)
WEAK_SECURITY_MODES = {"OPEN", "WEP-64Bits", "WEP-128Bits", "WPAPSK", "WPAPSKWPA2PSK", "Open/EnhancedOpen"}
SENSITIVE_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    5900: "VNC",
    6379: "Redis",
    27017: "MongoDB",
}
