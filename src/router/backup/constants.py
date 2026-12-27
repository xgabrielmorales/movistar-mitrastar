BACKUP_TRIGGER_PATH = "/cgi-bin/backupRestore.cgi"
BACKUP_TRIGGER_FIELDS = {"configFilter": "1"}
BACKUP_FILE_PATH = "/romfile.cfg"

SALT_MAGIC = b"Salted__"
SALT_SIZE = 8
BLOCK_BITS = 128
AES_KEY_SIZE = 32
AES_IV_SIZE = 16

ACCOUNTS_CONTAINER = "X_5067F0_Ext/LoginPrivilegeMgmt"
ACCOUNT_USERNAME = "UserName"
ACCOUNT_PASSWORD = "Password"
ACCOUNT_PRIVILEGE = "Privilege"
ACCOUNT_ENABLE = "Enable"

PPPOE_PATH = "WANDevice/i1/WANConnectionDevice/i1/WANPPPConnection/i1"
PPPOE_USERNAME = "Username"
PPPOE_PASSWORD = "Password"

WIFI_CONTAINER = "LANDevice/i1/WLANConfiguration"
WIFI_SSID = "SSID"
WIFI_PASSPHRASE = "PreSharedKey/i1/KeyPassphrase"

PLOAM_PATH = "DeviceInfo/X_5067F0_Ploam_Password"
SUPPORT_PASSWORD_PATH = "LANConfigSecurity/X_TELEFONICA_COM_SupportConfigPassword"

ACS_CONTAINER = "ManagementServer"
ACS_USERNAME = "Username"
ACS_PASSWORD = "Password"
ACS_CONNECTION_REQUEST_USERNAME = "ConnectionRequestUsername"
ACS_CONNECTION_REQUEST_PASSWORD = "ConnectionRequestPassword"

VOIP_PROFILE = "Services/VoiceService/i1/VoiceProfile/i1"
VOIP_SIP = f"{VOIP_PROFILE}/SIP"
VOIP_LINES_CONTAINER = f"{VOIP_PROFILE}/Line"
VOIP_DOMAIN = "UserAgentDomain"
VOIP_REGISTRAR = "RegistrarServer"
VOIP_PROXY = "ProxyServer"
VOIP_OUTBOUND_PROXY = "OutboundProxy"
VOIP_LINE_NUMBER = "DirectoryNumber"
VOIP_LINE_AUTH_USERNAME = "SIP/AuthUserName"
VOIP_LINE_AUTH_PASSWORD = "SIP/AuthPassword"

SUPERUSER_PRIVILEGE = "F"
ENABLED_FLAG = "1"
