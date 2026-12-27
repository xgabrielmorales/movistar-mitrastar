from router.common.exceptions import RouterError


class WifiError(RouterError):
    pass


class UnsupportedSecurityModeError(WifiError):
    pass


class InvalidChannelError(WifiError):
    pass


class DuplicateSsidError(WifiError):
    pass
