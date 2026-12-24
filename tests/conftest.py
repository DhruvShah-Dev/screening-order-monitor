import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture(scope="session")
def world():
    from screening_monitor.plant import plant_world
    return plant_world(3)
