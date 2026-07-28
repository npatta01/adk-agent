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
        "repo": ["https://github.com/absurdwall/search-agent-study-group.git"],
        "branch": ["main"],
        "targetPath": ["search-agent-study-group"],
        "urlpath": ["lab/tree/search-agent-study-group"],
    }
