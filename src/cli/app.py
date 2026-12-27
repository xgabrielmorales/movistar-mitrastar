import sys

import typer
from pydantic import ValidationError

from cli.backup.commands import app as backup_app
from cli.common.constants import SETTINGS, TOOLS
from cli.common.output import describe_error
from cli.credentials.commands import app as credentials_app
from cli.devices.commands import app as devices_app
from cli.dhcp.commands import app as dhcp_app
from cli.dmz.commands import app as dmz_app
from cli.dns.commands import app as dns_app
from cli.lan.commands import app as lan_app
from cli.mac_filter.commands import app as mac_filter_app
from cli.opah.commands import app as opah_app
from cli.overview.commands import app as overview_app
from cli.port_forwarding.commands import app as port_forwarding_app
from cli.static_dhcp.commands import app as static_dhcp_app
from cli.status.commands import app as status_app
from cli.system.commands import app as system_app
from cli.wan.commands import app as wan_app
from cli.wifi.commands import app as wifi_app
from router.common.exceptions import RouterError

app = typer.Typer(
    help="Control del router Movistar MitraStar. Los cambios se simulan salvo que añadas --apply.",
    no_args_is_help=True,
    pretty_exceptions_show_locals=False,
)
app.add_typer(
    typer_instance=overview_app,
)
app.add_typer(
    typer_instance=status_app,
)
app.add_typer(
    typer_instance=devices_app,
)
app.add_typer(
    typer_instance=system_app,
)
app.add_typer(
    typer_instance=dns_app,
    name="dns",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=lan_app,
    name="lan",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=dhcp_app,
    name="dhcp",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=static_dhcp_app,
    name="leases",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=port_forwarding_app,
    name="ports",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=dmz_app,
    name="dmz",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=wan_app,
    name="wan",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=wifi_app,
    name="wifi",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=mac_filter_app,
    name="mac-filter",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=opah_app,
    name="opah",
    rich_help_panel=SETTINGS,
)
app.add_typer(
    typer_instance=credentials_app,
    name="credentials",
    rich_help_panel=TOOLS,
)
app.add_typer(
    typer_instance=backup_app,
    name="backup",
    rich_help_panel=TOOLS,
)


def main() -> None:
    try:
        app()
    except (RouterError, ValidationError) as error:
        sys.exit(f"Error: {describe_error(error=error)}")
