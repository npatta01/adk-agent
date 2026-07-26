from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse
import runpy
import sys


CONFIG = Path(__file__).parents[1] / "infra" / "tljh-gcp" / "workshop.py"


def test_config_starts_nbgitpuller_and_injects_shared_environment(monkeypatch):
    config = SimpleNamespace(Spawner=SimpleNamespace())
    loaded_paths = []

    def dotenv_values(path):
        loaded_paths.append(path)
        return {
            "OPENROUTER_API_KEY": "shared-key",
            "LANGFUSE_BASE_URL": "https://us.cloud.langfuse.com",
            "EMPTY_VALUE": "",
            "IGNORED_VALUE": None,
        }

    monkeypatch.setitem(
        sys.modules,
        "dotenv",
        SimpleNamespace(dotenv_values=dotenv_values),
    )
    runpy.run_path(str(CONFIG), init_globals={"c": config})

    assert loaded_paths == ["/srv/search-workshop/.env"]
    assert config.Spawner.environment == {
        "OPENROUTER_API_KEY": "shared-key",
        "LANGFUSE_BASE_URL": "https://us.cloud.langfuse.com",
        "EMPTY_VALUE": "",
    }

    default_url = urlparse(config.Spawner.default_url)
    assert default_url.path == "/git-pull"
    assert parse_qs(default_url.query) == {
        "repo": ["https://github.com/absurdwall/search-agent-study-group.git"],
        "branch": ["main"],
        "targetPath": ["search-agent-study-group"],
        "urlpath": ["lab/tree/search-agent-study-group"],
    }
