INITIAL_VALUE_PATTERN = r'document\.general\.{field}\b[^;\n]*?decodeURIComponent\("([^"]*)"\)'
CURRENT_CHANNEL_PATTERN = r"var\s+Channel\s*=\s*'(\d+)'"
POSSIBLE_CHANNELS_PATTERN = r"var\s+PossibleChannels\s*=\s*'([\d,]*)'"
AUTOMATIC_CHANNEL = 0
FIRST_REGION = "0"
SECURITY_MODE_PSK = "3"
SUPPORTED_SECURITY_MODES = ("WPA2PSK", "WPA2/WPA3", "WPA3")
MAX_SSID_BYTES = 32
FORBIDDEN_SSID = "quantenna"
FORBIDDEN_PASSWORD = "qtn01234"
