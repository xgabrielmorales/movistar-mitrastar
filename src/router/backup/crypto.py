import hashlib
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7
from pydantic import SecretStr

from router.backup.constants import (
    AES_IV_SIZE,
    AES_KEY_SIZE,
    BLOCK_BITS,
    SALT_MAGIC,
    SALT_SIZE,
)
from router.backup.exceptions import BackupFormatError, BackupKeyMissingError


def require_key(
    key: SecretStr | None,
) -> SecretStr:
    if key is None or not key.get_secret_value():
        ERROR_MSG = "Falta ROUTER_BACKUP_KEY: hace falta para cifrar o descifrar el backup."
        raise BackupKeyMissingError(ERROR_MSG)
    return key


def _derive_key_iv(
    key: SecretStr,
    salt: bytes,
) -> tuple[bytes, bytes]:
    passphrase = key.get_secret_value().encode()
    material = b""
    block = b""
    while len(material) < AES_KEY_SIZE + AES_IV_SIZE:
        block = hashlib.md5(
            block + passphrase + salt,
            usedforsecurity=False,
        ).digest()
        material += block
    return material[:AES_KEY_SIZE], material[AES_KEY_SIZE : AES_KEY_SIZE + AES_IV_SIZE]


def decrypt(
    romfile: bytes,
    key: SecretStr,
) -> bytes:
    header = len(SALT_MAGIC) + SALT_SIZE
    if not romfile.startswith(SALT_MAGIC) or len(romfile) <= header:
        ERROR_MSG = "El fichero no es un backup cifrado del router (falta la cabecera 'Salted__')."
        raise BackupFormatError(ERROR_MSG)
    salt = romfile[len(SALT_MAGIC) : header]
    ciphertext = romfile[header:]
    if len(ciphertext) % AES_IV_SIZE != 0:
        ERROR_MSG = "El backup está truncado o dañado: el tamaño cifrado no es válido."
        raise BackupFormatError(ERROR_MSG)
    aes_key, iv = _derive_key_iv(
        key=key,
        salt=salt,
    )
    decryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = PKCS7(BLOCK_BITS).unpadder()
    try:
        return unpadder.update(padded) + unpadder.finalize()
    except ValueError as error:
        ERROR_MSG = "No se pudo descifrar el backup: clave incorrecta o fichero dañado."
        raise BackupFormatError(ERROR_MSG) from error


def encrypt(
    config_xml: bytes,
    key: SecretStr,
) -> bytes:
    salt = os.urandom(SALT_SIZE)
    aes_key, iv = _derive_key_iv(
        key=key,
        salt=salt,
    )
    padder = PKCS7(BLOCK_BITS).padder()
    padded = padder.update(config_xml) + padder.finalize()
    encryptor = Cipher(algorithms.AES(aes_key), modes.CBC(iv)).encryptor()
    return SALT_MAGIC + salt + encryptor.update(padded) + encryptor.finalize()
