import typer

from cli.common.constants import MODIFY, READ
from cli.common.options import ApplyOption
from cli.common.output import show
from cli.common.session import change, query

app = typer.Typer(
    help="Agente OPAH de Telefónica (telemetría y control remoto por Azure IoT).",
    no_args_is_help=True,
)


@app.command(
    name="status",
    help="Indica si el agente OPAH está activado en la configuración.",
    rich_help_panel=READ,
)
def show_status() -> None:
    show(
        item=query(
            operation=lambda router: router.opah.status(),
        ),
    )


@app.command(
    name="disable",
    help="Desactiva OPAH (Enable=0) por backup. Reinicia el router y se pierde el control parental de la app.",
    rich_help_panel=MODIFY,
)
def disable_opah(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.opah.disable(),
        apply=apply,
    )


@app.command(
    name="enable",
    help="Reactiva OPAH (Enable=1) por backup. Reinicia el router.",
    rich_help_panel=MODIFY,
)
def enable_opah(
    apply: ApplyOption = False,
) -> None:
    change(
        operation=lambda router: router.opah.enable(),
        apply=apply,
    )
