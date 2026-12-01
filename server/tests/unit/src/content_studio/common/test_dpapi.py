"""DPAPI con ctypes (spec 044, D-5)."""

from __future__ import annotations

import sys

import pytest

from content_studio.common import dpapi

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='DPAPI solo existe en Windows')


def test_round_trip_of_a_blob_larger_than_the_credential_manager_limit():
    data = b'x' * 9000

    blob = dpapi.protect(data)

    assert blob != data and data not in blob
    assert dpapi.unprotect(blob) == data


def test_unprotect_rejects_garbage():
    with pytest.raises(OSError):
        dpapi.unprotect(b'no-es-dpapi')
