from router.common.exceptions import RouterError


class StaticLeaseError(RouterError):
    pass


class StaticLeaseNotFoundError(StaticLeaseError):
    pass


class StaticLeaseConflictError(StaticLeaseError):
    pass


class StaticLeaseLimitError(StaticLeaseError):
    pass
