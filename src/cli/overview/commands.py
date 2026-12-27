import typer

from cli.common.constants import READ
from cli.common.session import query
from router.overview.report import render_report

app = typer.Typer()


@app.command(
    name="overview",
    help="Informe completo con avisos de seguridad.",
    rich_help_panel=READ,
)
def show_overview() -> None:
    typer.echo(
        message=render_report(
            overview=query(
                operation=lambda router: router.overview.get(),
            ),
        ),
    )
