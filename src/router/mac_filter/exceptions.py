from router.common.exceptions import RouterError


class MacFilterError(RouterError):
    pass


class MacNotFilteredError(MacFilterError):
    pass


class MacAlreadyFilteredError(MacFilterError):
    pass


class MacFilterLimitError(MacFilterError):
    pass


class EmptyAllowListError(MacFilterError):
    pass
