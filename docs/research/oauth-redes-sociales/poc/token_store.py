"""Tokens en Windows: Administrador de credenciales (CredWriteW/CredReadW) y DPAPI (CryptProtectData), con ctypes.

Prueba real en este equipo, sin red. Un blob del Administrador de credenciales admite como máximo 2560 bytes
(CRED_MAX_CREDENTIAL_BLOB_SIZE = 5 * 512): un JSON con access, refresh e id_token de Google o Meta cabe, pero un JWT
largo puede no caber. La alternativa es cifrar con DPAPI (ligado al usuario de Windows) y guardar el blob en la base.
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes

CRED_TYPE_GENERIC = 1
CRED_PERSIST_LOCAL_MACHINE = 2
MAX_BLOB = 5 * 512


class Credential(ctypes.Structure):
    """CREDENTIALW de wincred.h."""

    _fields_ = [
        ('Flags', wintypes.DWORD),
        ('Type', wintypes.DWORD),
        ('TargetName', wintypes.LPWSTR),
        ('Comment', wintypes.LPWSTR),
        ('LastWritten', wintypes.FILETIME),
        ('CredentialBlobSize', wintypes.DWORD),
        ('CredentialBlob', ctypes.POINTER(ctypes.c_ubyte)),
        ('Persist', wintypes.DWORD),
        ('AttributeCount', wintypes.DWORD),
        ('Attributes', ctypes.c_void_p),
        ('TargetAlias', wintypes.LPWSTR),
        ('UserName', wintypes.LPWSTR),
    ]


class Blob(ctypes.Structure):
    """DATA_BLOB de dpapi.h."""

    _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]


def _advapi() -> ctypes.WinDLL:
    lib = ctypes.WinDLL('advapi32', use_last_error=True)
    lib.CredReadW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.POINTER(Credential)),
    ]
    lib.CredWriteW.argtypes = [ctypes.POINTER(Credential), wintypes.DWORD]
    lib.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
    lib.CredFree.argtypes = [ctypes.c_void_p]
    return lib


def save(target: str, secret: bytes, user: str = 'content-studio') -> int:
    """Guarda secret en target; devuelve 0 o el código de GetLastError (1783 si pasa de 2560 bytes)."""
    buf = (ctypes.c_ubyte * len(secret)).from_buffer_copy(secret)
    cred = Credential(
        Type=CRED_TYPE_GENERIC,
        TargetName=target,
        CredentialBlobSize=len(secret),
        CredentialBlob=ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte)),
        Persist=CRED_PERSIST_LOCAL_MACHINE,
        UserName=user,
    )
    return 0 if _advapi().CredWriteW(ctypes.byref(cred), 0) else ctypes.get_last_error()


def load(target: str) -> bytes | None:
    """El secret guardado en target, o None si no existe."""
    lib = _advapi()
    ptr = ctypes.POINTER(Credential)()
    if not lib.CredReadW(target, CRED_TYPE_GENERIC, 0, ctypes.byref(ptr)):
        return None
    try:
        return ctypes.string_at(ptr.contents.CredentialBlob, ptr.contents.CredentialBlobSize)
    finally:
        lib.CredFree(ptr)


def delete(target: str) -> bool:
    """Borra target (al desconectar la cuenta)."""
    return bool(_advapi().CredDeleteW(target, CRED_TYPE_GENERIC, 0))


def _dpapi(fn_name: str, data: bytes) -> bytes:
    crypt = ctypes.WinDLL('crypt32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32')
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    fn = getattr(crypt, fn_name)
    fn.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    fn.argtypes += [wintypes.DWORD, ctypes.POINTER(Blob)]
    src = ctypes.create_string_buffer(data, len(data))
    inp, out = Blob(len(data), ctypes.cast(src, ctypes.POINTER(ctypes.c_char))), Blob()
    if not fn(ctypes.byref(inp), None, None, None, None, 0, ctypes.byref(out)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        kernel.LocalFree(out.pbData)


def protect(data: bytes) -> bytes:
    """Cifra con DPAPI para el usuario actual (sin tope de tamaño práctico)."""
    return _dpapi('CryptProtectData', data)


def unprotect(data: bytes) -> bytes:
    """Descifra un blob de protect (solo el mismo usuario de Windows puede)."""
    return _dpapi('CryptUnprotectData', data)


def available() -> bool:
    """Solo en Windows."""
    return sys.platform == 'win32'
