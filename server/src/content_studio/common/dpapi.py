"""DPAPI de Windows con ctypes (spec 044, D-5): cifra datos para el usuario actual, sin tope de tamaño práctico.

Solo este usuario de Windows descifra lo que cifra. El Administrador de credenciales no sirve para los tokens de
ChatGPT: rechaza más de 2560 bytes (error 1783, PoC de `docs/research/oauth-redes-sociales/`).
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes


class _Blob(ctypes.Structure):
    _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]


def available() -> bool:
    """DPAPI solo existe en Windows."""
    return sys.platform == 'win32'


def _call(name: str, data: bytes) -> bytes:
    crypt = ctypes.WinDLL('crypt32', use_last_error=True)  # type: ignore[attr-defined]
    kernel = ctypes.WinDLL('kernel32')  # type: ignore[attr-defined]
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    function = getattr(crypt, name)
    function.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    function.argtypes += [wintypes.DWORD, ctypes.POINTER(_Blob)]
    source = ctypes.create_string_buffer(data, len(data))
    given, found = _Blob(len(data), ctypes.cast(source, ctypes.POINTER(ctypes.c_char))), _Blob()
    if not function(ctypes.byref(given), None, None, None, None, 0, ctypes.byref(found)):
        raise ctypes.WinError(ctypes.get_last_error())  # type: ignore[attr-defined]
    try:
        return ctypes.string_at(found.pbData, found.cbData)
    finally:
        kernel.LocalFree(found.pbData)


def protect(data: bytes) -> bytes:
    """Cifra `data` para el usuario actual de Windows."""
    return _call('CryptProtectData', data)


def unprotect(blob: bytes) -> bytes:
    """Descifra un blob de `protect` (falla con otro usuario de Windows)."""
    return _call('CryptUnprotectData', blob)
