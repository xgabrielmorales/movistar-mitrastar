from router.common.exceptions import RouterError


class PortForwardingError(RouterError):
    pass


class PortRuleNotFoundError(PortForwardingError):
    pass


class PortConflictError(PortForwardingError):
    pass


class PortRuleLimitError(PortForwardingError):
    pass
