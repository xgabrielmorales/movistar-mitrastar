CONNECTED_DEVICES_PATH = "/cgi-bin/connection_icon_list.cgi"
CONNECTED_DEVICES_MARKER = "wirelessFrame"
FRAME_PATTERN = r'<ul class="(wirelessFrame|wiredFrame)">'
DEVICE_PATTERN = r'title="([^"]*)&([0-9A-Fa-f:]{17})"[^>]*nodeClicked\(\'&IP=([^&]*)'
STATION_LIST_SUFFIXES = ("", "1", "2")
STATION_COLUMNS = 6
