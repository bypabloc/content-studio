"""Base temporal para las tareas que leen la base en `prepare`."""

import pytest

from content_studio.db import connection, schema


@pytest.fixture
def conn(tmp_path):
    found = connection.connect(tmp_path / 'base.db')
    schema.migrate(found)
    yield found
    found.close()
