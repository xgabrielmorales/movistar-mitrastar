from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption, JsonOption, MacArgument, parse_ip
from cli.common.output import show_list
from cli.common.session import change, query
from cli.static_dhcp.constants import LEASE_COLUMNS
from router.overview.report import on_off

app = typer.Typer(
    help="IP estáticas por dirección MAC.",
    no_args_is_help=True,
)


@app.command(
    name="list",
    help="Muestra las IP estáticas.",
    rich_help_panel=READ,
)
def list_leases(
    as_json: JsonOption = False,
) -> None:
    static_leases = query(
        operation=lambda router: router.static_dhcp.list_leases(),
    )
    show_list(
        items=static_leases,
        columns=LEASE_COLUMNS,
        rows=[
            (
                lease.mac,
                lease.ip,
                on_off(
                    value=lease.active,
                ),
            )
            for lease in static_leases
        ],
        as_json=as_json,
    )


@app.command(
    name="set",
    help="Asigna una IP fija a un dispositivo.",
    rich_help_panel=MODIFY,
)
def set_lease(
    mac: MacArgument,
    ip: Annotated[
        IPv4Address,
        typer.Argument(
            parser=parse_ip,
            metavar="IP",
            help="IP que recibirá.",
        ),
    ],
    active: Annotated[
        bool,
        typer.Option(
            "--active/--inactive",
            help="Deja la asignación activa o solo guardada.",
        ),
    ] = True,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.static_dhcp.assign(
            mac=mac,
            ip=ip,
            active=active,
        ),
        apply=apply,
    )


@app.command(
    name="remove",
    help="Borra la IP fija de un dispositivo.",
    rich_help_panel=MODIFY,
)
def remove_lease(
    mac: MacArgument,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.static_dhcp.remove(
            mac=mac,
        ),
        apply=apply,
    )


@app.command(
    name="status",
    help="Indica si el router aplica las IP estáticas.",
    rich_help_panel=READ,
)
def show_leases_status() -> None:
    typer.echo(
        message=f"IP estáticas: {on_off(value=query(operation=lambda router: router.static_dhcp.is_enabled()))}",
    )


@app.command(
    name="on",
    help="Activa las IP estáticas.",
    rich_help_panel=MODIFY,
)
def enable_leases(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.static_dhcp.set_enabled(
            enabled=True,
        ),
        apply=apply,
    )


@app.command(
    name="off",
    help="Desactiva las IP estáticas sin borrarlas.",
    rich_help_panel=MODIFY,
)
def disable_leases(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.static_dhcp.set_enabled(
            enabled=False,
        ),
        apply=apply,
    )
