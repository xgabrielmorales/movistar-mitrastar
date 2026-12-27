class RouterError(Exception):
    pass


class RouterConnectionError(RouterError):
    pass


class AccessDeniedError(RouterError):
    pass


class UnexpectedPageError(RouterError):
    pass


class ChangeNotConfirmedError(RouterError):
    pass


class ChangeRevertedError(ChangeNotConfirmedError):
    pass
