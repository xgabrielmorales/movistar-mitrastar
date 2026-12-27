from ipaddress import IPv4Address
from typing import Annotated

import typer

from cli.common.constants import MAX_PORT, MAX_SSID_INDEX, MIN_PORT
from cli.common.exceptions import InvalidIpAddressError, InvalidMacAddressError
from router import WifiBand
from router.common.schemas import normalize_device_mac


def parse_ip(
    value: str,
) -> IPv4Address:
    try:
        return IPv4Address(
            address=value,
        )
    except ValueError as error:
        ERROR_MSG = f"{value!r} no es una dirección IPv4."
        raise InvalidIpAddressError(
            message=ERROR_MSG,
        ) from error


def parse_mac(
    value: str,
) -> str:
    try:
        return normalize_device_mac(
            value=value,
        )
    except ValueError as error:
        raise InvalidMacAddressError(
            message=str(
                object=error,
            ),
        ) from error


ApplyOption = Annotated[
    bool,
    typer.Option(
        "--apply",
        help="Envía el cambio; sin esto solo se simula.",
    ),
]
JsonOption = Annotated[
    bool,
    typer.Option(
        "--json",
        help="Muestra JSON en lugar de una tabla.",
    ),
]
BandArgument = Annotated[
    WifiBand,
    typer.Argument(
        case_sensitive=False,
        help="Banda WiFi.",
    ),
]
SsidIndexOption = Annotated[
    int,
    typer.Option(
        min=0,
        max=MAX_SSID_INDEX,
        help="Red de la banda; 0 es la principal.",
    ),
]
MacArgument = Annotated[
    str,
    typer.Argument(
        parser=parse_mac,
        metavar="MAC",
        help="MAC del dispositivo.",
    ),
]
ExternalPortArgument = Annotated[
    int,
    typer.Argument(
        min=MIN_PORT,
        max=MAX_PORT,
        help="Puerto visto desde internet.",
    ),
]
