LAN_SETUP_PATH = "/cgi-bin/lanSetup.cgi"
ISP_DNS_PATTERN = r'function doDNSTypeChange{position}\(\)[\s\S]*?case 0:\s*var\s+tmp\s*=\s*"([^"]*)"'
OPTION_ENABLED_PATTERN = r'if\s*\(\s*"([^"]*)"\s*==\s*"Yes"\s*\)\s*\{{\s*document\.uiViewLanForm\.{radio}\['
OPTION_VALUE_PATTERN = r'document\.uiViewLanForm\.{field}\.value\s*=\s*base64\.decode\(\s*"([^"]*)"\)'
OPTION_ATTRIBUTE_PATTERN = r'document\.uiViewLanForm\.{field}\.value\s*=\s*"([^"]*)"'
DHCP_OPTION_240 = "240"
DHCP_DISABLED = "0"
DHCP_SERVER = "1"
DHCP_RELAY = "2"
