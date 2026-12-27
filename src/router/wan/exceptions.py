from router.common.exceptions import RouterError


class WanError(RouterError):
    pass


class WanConnectionNotFoundError(WanError):
    pass


class WanModeAlreadyActiveError(WanError):
    pass
