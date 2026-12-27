import typer


class InvalidIpAddressError(typer.BadParameter):
    pass


class InvalidMacAddressError(typer.BadParameter):
    pass
