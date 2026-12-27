from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MAX_PORT, MIN_PORT, MODIFY, READ
from cli.common.options import ApplyOption, ExternalPortArgument, JsonOption, parse_ip
from cli.common.output import show_list
from cli.common.session import change, query
from cli.port_forwarding.constants import RULE_COLUMNS
from router.overview.report import on_off
from router.port_forwarding.schemas import Protocol

app = typer.Typer(
    help="Puertos abiertos hacia la red local.",
    no_args_is_help=True,
)


def port_range(
    start: int,
    end: int,
) -> str:
    return (
        str(
            object=start,
        )
        if start == end
        else f"{start}-{end}"
    )


@app.command(
    name="list",
    help="Muestra las reglas de puertos.",
    rich_help_panel=READ,
)
def list_ports(
    as_json: JsonOption = False,
) -> None:
    rules = query(
        operation=lambda router: router.port_forwarding.list_rules(),
    )
    show_list(
        items=rules,
        columns=RULE_COLUMNS,
        rows=[
            (
                rule.name,
                rule.protocol,
                port_range(
                    start=rule.external_start,
                    end=rule.external_end,
                ),
                rule.internal_ip,
                port_range(
                    start=rule.internal_start,
                    end=rule.internal_end,
                ),
                on_off(
                    value=rule.active,
                ),
            )
            for rule in rules
        ],
        as_json=as_json,
    )


@app.command(
    name="open",
    help="Abre un puerto, o un rango, hacia un equipo.",
    rich_help_panel=MODIFY,
)
def open_port(
    external_port: ExternalPortArgument,
    internal_ip: Annotated[
        IPv4Address,
        typer.Argument(
            parser=parse_ip,
            metavar="IP",
            help="Equipo de destino.",
        ),
    ],
    internal_port: Annotated[
        int | None,
        typer.Option(
            min=MIN_PORT,
            max=MAX_PORT,
            help="Puerto del equipo; por defecto, el externo.",
        ),
    ] = None,
    external_port_end: Annotated[
        int | None,
        typer.Option(
            min=MIN_PORT,
            max=MAX_PORT,
            help="Último puerto externo, para abrir un rango.",
        ),
    ] = None,
    protocol: Annotated[
        Protocol,
        typer.Option(
            case_sensitive=False,
            help="Protocolo.",
        ),
    ] = Protocol.TCP,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.port_forwarding.open_port(
            external_port=external_port,
            internal_ip=internal_ip,
            internal_port=internal_port,
            protocol=protocol,
            external_port_end=external_port_end,
        ),
        apply=apply,
    )


@app.command(
    name="close",
    help="Borra la regla que empieza en ese puerto.",
    rich_help_panel=MODIFY,
)
def close_port(
    external_port: ExternalPortArgument,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.port_forwarding.close_port(
            external_port=external_port,
        ),
        apply=apply,
    )


@app.command(
    name="enable",
    help="Activa una regla existente.",
    rich_help_panel=MODIFY,
)
def enable_port(
    external_port: ExternalPortArgument,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.port_forwarding.set_rule_enabled(
            external_port=external_port,
            enabled=True,
        ),
        apply=apply,
    )


@app.command(
    name="disable",
    help="Desactiva una regla sin borrarla.",
    rich_help_panel=MODIFY,
)
def disable_port(
    external_port: ExternalPortArgument,
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.port_forwarding.set_rule_enabled(
            external_port=external_port,
            enabled=False,
        ),
        apply=apply,
    )
