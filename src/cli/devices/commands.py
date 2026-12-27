import typer

from cli.common.constants import READ
from cli.common.options import JsonOption
from cli.common.output import show_list
from cli.common.session import query
from cli.devices.constants import DEVICE_COLUMNS, STATION_COLUMNS

app = typer.Typer()


@app.command(
    name="devices",
    help="Dispositivos conectados.",
    rich_help_panel=READ,
)
def list_devices(
    as_json: JsonOption = False,
) -> None:
    devices = query(
        operation=lambda router: router.devices.list_connected(),
    )
    show_list(
        items=devices,
        columns=DEVICE_COLUMNS,
        rows=[(device.name, device.ip, device.mac, device.connection) for device in devices],
        as_json=as_json,
    )


@app.command(
    name="stations",
    help="Señal y velocidad de los clientes WiFi.",
    rich_help_panel=READ,
)
def list_stations(
    as_json: JsonOption = False,
) -> None:
    stations = query(
        operation=lambda router: router.devices.list_wifi_stations(),
    )
    show_list(
        items=stations,
        columns=STATION_COLUMNS,
        rows=[
            (
                station.band,
                station.ssid_index,
                station.mac,
                station.ip,
                station.rate_mbps,
                station.rssi_dbm,
                "sí" if station.associated else "no",
            )
            for station in stations
        ],
        as_json=as_json,
    )
