from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
import runpy


CONFIG = Path(__file__).parents[1] / "infra" / "tljh-gcp" / "workshop.py"


def test_config_starts_nbgitpuller():
    config = SimpleNamespace(Spawner=SimpleNamespace())
    runpy.run_path(str(CONFIG), init_globals={"c": config})

    default_url = urlparse(config.Spawner.default_url)
    assert default_url.path == "/git-pull"
    assert parse_qs(default_url.query) == {
        "repo": ["file:///srv/search-workshop/course.git"],
        "branch": ["main"],
        "targetPath": ["adk-agent"],
        "urlpath": ["lab/tree/adk-agent/presentations/pydata-global-2026/notebooks/00_setup.ipynb"],
    }
