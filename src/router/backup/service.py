from dataclasses import dataclass

from pydantic import SecretStr

from router.backup.constants import (
    ACCOUNT_ENABLE,
    ACCOUNT_PASSWORD,
    ACCOUNT_PRIVILEGE,
    ACCOUNT_USERNAME,
    ACCOUNTS_CONTAINER,
    ACS_CONNECTION_REQUEST_PASSWORD,
    ACS_CONNECTION_REQUEST_USERNAME,
    ACS_CONTAINER,
    ACS_PASSWORD,
    ACS_USERNAME,
    BACKUP_FILE_PATH,
    BACKUP_TRIGGER_FIELDS,
    BACKUP_TRIGGER_PATH,
    ENABLED_FLAG,
    PLOAM_PATH,
    PPPOE_PASSWORD,
    PPPOE_PATH,
    PPPOE_USERNAME,
    SALT_MAGIC,
    SUPERUSER_PRIVILEGE,
    SUPPORT_PASSWORD_PATH,
    VOIP_DOMAIN,
    VOIP_LINE_AUTH_PASSWORD,
    VOIP_LINE_AUTH_USERNAME,
    VOIP_LINE_NUMBER,
    VOIP_LINES_CONTAINER,
    VOIP_OUTBOUND_PROXY,
    VOIP_PROXY,
    VOIP_REGISTRAR,
    VOIP_SIP,
    WIFI_CONTAINER,
    WIFI_PASSPHRASE,
    WIFI_SSID,
)
from router.backup.crypto import decrypt, require_key
from router.backup.document import ConfigDocument
from router.backup.exceptions import BackupFormatError
from router.backup.schemas import (
    AcsCredentials,
    GponCredentials,
    LocalAccount,
    PppoeAccount,
    RouterCredentials,
    SipLine,
    VoipCredentials,
    WifiCredential,
)
from router.common.gateway import RouterGateway


def _is_superuser(
    privilege: str,
) -> bool:
    mask = privilege.replace(" ", "")
    return len(mask) > 0 and set(mask) == {SUPERUSER_PRIVILEGE}


@dataclass(
    frozen=True,
)
class BackupService:
    gateway: RouterGateway
    key: SecretStr | None

    def download(self) -> bytes:
        romfile = self.gateway.download(
            trigger_path=BACKUP_TRIGGER_PATH,
            trigger_fields=BACKUP_TRIGGER_FIELDS,
            file_path=BACKUP_FILE_PATH,
        )
        if not romfile.startswith(SALT_MAGIC):
            ERROR_MSG = (
                "El router no devolvió un backup cifrado; revisa que la sesión tenga permiso."
            )
            raise BackupFormatError(ERROR_MSG)
        return romfile

    def read_config(self) -> ConfigDocument:
        key = require_key(
            key=self.key,
        )
        return ConfigDocument.parse(
            config_xml=decrypt(
                romfile=self.download(),
                key=key,
            ),
        )

    def credentials(self) -> RouterCredentials:
        document = self.read_config()
        return RouterCredentials(
            accounts=self._accounts(document=document),
            pppoe=self._pppoe(document=document),
            wifi=self._wifi(document=document),
            gpon=self._gpon(document=document),
            acs=self._acs(document=document),
            voip=self._voip(document=document),
        )

    def local_accounts(self) -> list[LocalAccount]:
        return self._accounts(document=self.read_config())

    def pppoe(self) -> PppoeAccount:
        return self._pppoe(document=self.read_config())

    def wifi_passphrases(self) -> list[WifiCredential]:
        return self._wifi(document=self.read_config())

    def gpon(self) -> GponCredentials:
        return self._gpon(document=self.read_config())

    def acs(self) -> AcsCredentials:
        return self._acs(document=self.read_config())

    def voip(self) -> VoipCredentials:
        return self._voip(document=self.read_config())

    @staticmethod
    def _accounts(
        document: ConfigDocument,
    ) -> list[LocalAccount]:
        accounts: list[LocalAccount] = []
        for node in document.instances(container_path=ACCOUNTS_CONTAINER):
            username = document.text(path=ACCOUNT_USERNAME, base=node)
            if not username:
                continue
            privilege = document.text(path=ACCOUNT_PRIVILEGE, base=node)
            accounts.append(
                LocalAccount(
                    username=username,
                    password=SecretStr(document.text(path=ACCOUNT_PASSWORD, base=node)),
                    privilege=privilege,
                    superuser=_is_superuser(privilege=privilege),
                    enabled=document.text(path=ACCOUNT_ENABLE, base=node) == ENABLED_FLAG,
                ),
            )
        return accounts

    @staticmethod
    def _pppoe(
        document: ConfigDocument,
    ) -> PppoeAccount:
        base = document.require(path=PPPOE_PATH)
        return PppoeAccount(
            username=document.text(path=PPPOE_USERNAME, base=base),
            password=SecretStr(document.text(path=PPPOE_PASSWORD, base=base)),
        )

    @staticmethod
    def _wifi(
        document: ConfigDocument,
    ) -> list[WifiCredential]:
        networks: list[WifiCredential] = []
        for node in document.instances(container_path=WIFI_CONTAINER):
            ssid = document.text(path=WIFI_SSID, base=node)
            if not ssid:
                continue
            networks.append(
                WifiCredential(
                    ssid=ssid,
                    passphrase=SecretStr(document.text(path=WIFI_PASSPHRASE, base=node)),
                ),
            )
        return networks

    @staticmethod
    def _gpon(
        document: ConfigDocument,
    ) -> GponCredentials:
        return GponCredentials(
            ploam_password=SecretStr(document.text(path=PLOAM_PATH)),
            support_password=SecretStr(document.text(path=SUPPORT_PASSWORD_PATH)),
        )

    @staticmethod
    def _acs(
        document: ConfigDocument,
    ) -> AcsCredentials:
        base = document.require(path=ACS_CONTAINER)
        return AcsCredentials(
            username=document.text(path=ACS_USERNAME, base=base),
            password=SecretStr(document.text(path=ACS_PASSWORD, base=base)),
            connection_request_username=document.text(
                path=ACS_CONNECTION_REQUEST_USERNAME, base=base
            ),
            connection_request_password=SecretStr(
                document.text(path=ACS_CONNECTION_REQUEST_PASSWORD, base=base),
            ),
        )

    @staticmethod
    def _voip(
        document: ConfigDocument,
    ) -> VoipCredentials:
        sip = document.require(path=VOIP_SIP)
        lines = [
            SipLine(
                directory_number=document.text(path=VOIP_LINE_NUMBER, base=node),
                auth_username=document.text(path=VOIP_LINE_AUTH_USERNAME, base=node),
                auth_password=SecretStr(document.text(path=VOIP_LINE_AUTH_PASSWORD, base=node)),
            )
            for node in document.instances(container_path=VOIP_LINES_CONTAINER)
        ]
        return VoipCredentials(
            domain=document.text(path=VOIP_DOMAIN, base=sip),
            registrar=document.text(path=VOIP_REGISTRAR, base=sip),
            proxy=document.text(path=VOIP_PROXY, base=sip),
            outbound_proxy=document.text(path=VOIP_OUTBOUND_PROXY, base=sip),
            lines=lines,
        )
