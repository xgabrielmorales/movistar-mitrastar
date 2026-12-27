from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar
from urllib.parse import unquote

from pydantic import SecretStr

from router.common.html import HtmlForm, find_required
from router.common.schemas import WifiBand
from router.wifi.constants import (
    AUTOMATIC_CHANNEL,
    CURRENT_CHANNEL_PATTERN,
    FIRST_REGION,
    INITIAL_VALUE_PATTERN,
    POSSIBLE_CHANNELS_PATTERN,
    SECURITY_MODE_PSK,
)
from router.wifi.encryption import encrypt_password
from router.wifi.schemas import WifiNetwork


def as_flag(
    value: bool,
) -> str:
    return "1" if value else "0"


@dataclass
class WifiForm(ABC):
    path: ClassVar[str]
    band: ClassVar[WifiBand]
    enabled_field: ClassVar[str]
    other_band_prefix: ClassVar[str]
    page: str = field(
        repr=False,
    )
    _form: HtmlForm = field(
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._form = HtmlForm(
            page=self.page,
        )

    @abstractmethod
    def fields(
        self,
        network: WifiNetwork,
    ) -> dict[str, str]: ...

    def read(self) -> WifiNetwork:
        channels = find_required(
            pattern=POSSIBLE_CHANNELS_PATTERN,
            page=self.page,
            description="los canales WiFi",
        )
        return WifiNetwork(
            band=self.band,
            ssid=self._initial_value(
                field="SSID",
            ),
            password=SecretStr(
                secret_value=self._initial_value(
                    field="PreSharedKey",
                ),
            ),
            channel=int(
                find_required(
                    pattern=CURRENT_CHANNEL_PATTERN,
                    page=self.page,
                    description="el canal WiFi",
                )
            ),
            available_channels=[
                AUTOMATIC_CHANNEL,
                *(
                    int(channel)
                    for channel in channels.split(
                        sep=",",
                    )
                    if channel
                ),
            ],
            security=self._form.value(
                name="SecMode",
            ),
            enabled=self._form.is_checked(
                name=self.enabled_field,
            ),
            hidden=self._form.is_checked(
                name="HideSSID",
            ),
        )

    def other_ssids(self) -> set[str]:
        names = [f"SSID_{index}" for index in (1, 2, 3)]
        names += [f"{self.other_band_prefix}_SSID_{index}" for index in (0, 1, 2, 3)]
        return {
            self._form.value(
                name=name,
            )
            for name in names
        }

    def _encrypted_password(
        self,
        network: WifiNetwork,
    ) -> str:
        return encrypt_password(
            password=network.password.get_secret_value(),
            public_key=self._form.value(
                name="PublicKey",
            ),
        )

    def _initial_value(
        self,
        field: str,
    ) -> str:
        return unquote(
            string=find_required(
                pattern=INITIAL_VALUE_PATTERN.format(
                    field=field,
                ),
                page=self.page,
                description=f"el campo {field}",
            ),
        )


class Wifi24Form(WifiForm):
    path = "/cgi-bin/wlan_general.cgi"
    band = WifiBand.GHZ_2_4
    enabled_field = "APOn"
    other_band_prefix = "BAND5"

    def fields(
        self,
        network: WifiNetwork,
    ) -> dict[str, str]:
        return {
            "saveflag": "1",
            "APOn": as_flag(
                value=network.enabled,
            ),
            "wlRadio": as_flag(
                value=self._form.is_checked(
                    name="wlRadio",
                ),
            ),
            "SSID": network.ssid,
            "SSID_INDEX": self._form.value(
                name="SSID_INDEX",
            ),
            "HideSSID": as_flag(
                value=network.hidden,
            ),
            "WEP_Key1": self._form.value(
                name="WEP_Key1",
            ),
            "AuthMode": network.security,
            "PreSharedKey": self._encrypted_password(
                network=network,
            ),
            "DefWEPKey": "1",
            "EncrypTypeMode": (
                "AESEncryption"
                if network.security == "WPA2PSK"
                else self._form.value(
                    name="EncrypTypeMode",
                )
            ),
            "Channel": str(
                object=network.channel,
            ),
            "CurSecurityMode": SECURITY_MODE_PSK,
            "AutoWepKey": as_flag(
                value=self._form.is_checked(
                    name="Auto_Password",
                ),
            ),
            "HtExtcha": self._extension_channel(
                channel=network.channel,
            ),
            "WPSIsConfigured": "1",
            "WPSConfStatus": self._form.value(
                name="WPSConfStatus",
            ),
            "Group_Key_Update_Timer": self._form.value(
                name="Group_Key_Update_Timer",
            ),
        }

    def _extension_channel(
        self,
        channel: int,
    ) -> str:
        first_upper_channel = (
            7
            if self._form.value(
                name="CountryRegion",
            )
            == FIRST_REGION
            else 8
        )
        return as_flag(
            value=channel < first_upper_channel,
        )


class Wifi5Form(WifiForm):
    path = "/cgi-bin/wlan5_general.cgi"
    band = WifiBand.GHZ_5
    enabled_field = "WlEnbl"
    other_band_prefix = "BAND24"

    def fields(
        self,
        network: WifiNetwork,
    ) -> dict[str, str]:
        fixed_channel = network.channel != AUTOMATIC_CHANNEL
        is_wpa2 = network.security == "WPA2PSK"
        return {
            "sysSubmit": "Apply",
            "WlEnbl": as_flag(
                value=network.enabled,
            ),
            "wlRadio": as_flag(
                value=self._form.is_checked(
                    name="wlRadio",
                ),
            ),
            "SSID": network.ssid,
            "SSID_INDEX": self._form.value(
                name="SSID_INDEX",
            ),
            "EnableHideSsid": as_flag(
                value=network.hidden,
            ),
            "Channel": str(
                object=network.channel,
            ),
            "WpaAuthMode": "psk2" if is_wpa2 else network.security,
            "BeaconType": "11i" if is_wpa2 else network.security,
            "EnblAutoGenerateKeyPassphrase": as_flag(
                value=self._form.is_checked(
                    name="AutoGenerateKey",
                ),
            ),
            "PreSharedKey": self._encrypted_password(
                network=network,
            ),
            "WPSActiveFlag": self._form.value(
                name="WPSActiveFlag",
            ),
            "EnableSDfs": "0"
            if fixed_channel
            else self._form.value(
                name="EnableSDfs",
            ),
            "EnableScs": "false"
            if fixed_channel
            else self._form.value(
                name="EnableScs",
            ),
            "WpaEncryMode": "AESEncryption"
            if is_wpa2
            else self._form.value(
                name="EncryptionSelection",
            ),
            "Group_Key_Update_Timer": self._form.value(
                name="Group_Key_Update_Timer",
            ),
        }
