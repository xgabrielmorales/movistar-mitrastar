PORT_FORWARDING_PATH = "/cgi-bin/portForwarding.cgi"
RULE_LIST_PATH = "/cgi-bin/port_forwarding_list.cgi"
NEW_RULE_FORM_PATH = "/cgi-bin/portForwarding_add.cgi"
EDIT_RULE_FORM_PATH = "/cgi-bin/portForwarding_edit.cgi?reloadFlag=1&editnum={index}"
RULE_POSITION_PATTERN = r"PortForwarding_Name_(\d+)"
RULE_COUNT_PATTERN = r"var\s+currentRuleNumber\s*=\s*(\d+)"
RESERVED_PORT_PATTERN = r'var\s+{variable}\s*=\s*"(\d*)"'
RESERVED_UNLESS_UDP = ("conReqPort", "SIPconReqPort")
RESERVED_ALWAYS = ("HTTPconReqPort", "HTTPSconReqPort", "SSHconReqPort")
CUSTOM_SERVICE_NAME = "User Define"
MAX_RULES = 80
