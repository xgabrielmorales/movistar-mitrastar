import typer

from cli.common.constants import READ
from cli.common.output import show
from cli.common.session import query

app = typer.Typer()


@app.command(
    name="status",
    help="Modelo, firmware, WAN, CPU y puertos LAN.",
    rich_help_panel=READ,
)
def show_status() -> None:
    show(
        item=query(
            operation=lambda router: router.status.get(),
        ),
    )
