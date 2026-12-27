from dataclasses import dataclass

from router.backup.crypto import decrypt, encrypt, require_key
from router.backup.document import ConfigDocument
from router.backup.editor import set_scalar
from router.backup.service import BackupService
from router.common.schemas import FormSubmission
from router.opah.constants import (
    OPAH_CONTAINER,
    OPAH_DISABLED,
    OPAH_ENABLE_PATH,
    OPAH_ENABLE_TAG,
    OPAH_ENABLED,
    RESTORE_FILENAME,
)
from router.opah.exceptions import OpahAlreadyInStateError
from router.opah.schemas import OpahStatus
from router.system.service import SystemService


@dataclass(
    frozen=True,
)
class OpahService:
    backup: BackupService
    system: SystemService

    def status(self) -> OpahStatus:
        return OpahStatus(
            enabled=self.backup.read_config().text(
                path=OPAH_ENABLE_PATH,
            )
            == OPAH_ENABLED,
        )

    def enable(self) -> FormSubmission:
        return self._set(
            value=OPAH_ENABLED,
        )

    def disable(self) -> FormSubmission:
        return self._set(
            value=OPAH_DISABLED,
        )

    def _set(
        self,
        value: str,
    ) -> FormSubmission:
        key = require_key(
            key=self.backup.key,
        )
        config_xml = decrypt(
            romfile=self.backup.download(),
            key=key,
        )
        if ConfigDocument.parse(config_xml=config_xml).text(path=OPAH_ENABLE_PATH) == value:
            state = "activo" if value == OPAH_ENABLED else "desactivado"
            ERROR_MSG = f"El agente OPAH ya está {state}; no se reescribe el backup."
            raise OpahAlreadyInStateError(ERROR_MSG)

        romfile = encrypt(
            config_xml=set_scalar(
                config_xml=config_xml,
                container_tag=OPAH_CONTAINER,
                child_tag=OPAH_ENABLE_TAG,
                value=value,
            ),
            key=key,
        )
        return self.system.restore_bytes(
            filename=RESTORE_FILENAME,
            content=romfile,
        )
