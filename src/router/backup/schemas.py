from pydantic import SecretStr

from router.common.schemas import RouterModel


class LocalAccount(RouterModel):
    username: str
    password: SecretStr
    privilege: str
    superuser: bool
    enabled: bool


class PppoeAccount(RouterModel):
    username: str
    password: SecretStr


class WifiCredential(RouterModel):
    ssid: str
    passphrase: SecretStr


class GponCredentials(RouterModel):
    ploam_password: SecretStr
    support_password: SecretStr


class AcsCredentials(RouterModel):
    username: str
    password: SecretStr
    connection_request_username: str
    connection_request_password: SecretStr


class SipLine(RouterModel):
    directory_number: str
    auth_username: str
    auth_password: SecretStr


class VoipCredentials(RouterModel):
    domain: str
    registrar: str
    proxy: str
    outbound_proxy: str
    lines: list[SipLine]


class RouterCredentials(RouterModel):
    accounts: list[LocalAccount]
    pppoe: PppoeAccount
    wifi: list[WifiCredential]
    gpon: GponCredentials
    acs: AcsCredentials
    voip: VoipCredentials
