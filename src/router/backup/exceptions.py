from router.common.exceptions import RouterError


class BackupError(RouterError):
    pass


class BackupFormatError(BackupError):
    pass


class BackupKeyMissingError(BackupError):
    pass
