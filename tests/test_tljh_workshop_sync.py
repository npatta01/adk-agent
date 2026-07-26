from pathlib import Path
from types import SimpleNamespace
import runpy
import sys


CONFIG = Path(__file__).parents[1] / "infra" / "tljh-gcp" / "shared-workshop-env.py"


def test_pre_spawn_syncs_repo_as_user_and_links_shared_env(tmp_path, monkeypatch):
    config = SimpleNamespace(Spawner=SimpleNamespace())
    ensured = []
    fake_user_module = SimpleNamespace(ensure_user=ensured.append)
    fake_tljh_module = SimpleNamespace(user=fake_user_module)
    fake_spawner_module = SimpleNamespace(
        generate_system_username=lambda username: username
    )
    monkeypatch.setitem(sys.modules, "tljh", fake_tljh_module)
    monkeypatch.setitem(
        sys.modules, "tljh.user_creating_spawner", fake_spawner_module
    )
    module = runpy.run_path(str(CONFIG), init_globals={"c": config})
    assert config.Spawner.pre_spawn_hook is module["link_shared_workshop_env"]

    account_home = tmp_path / "home"
    account_home.mkdir()
    account = SimpleNamespace(
        pw_name="jupyter-example",
        pw_dir=str(account_home),
        pw_uid=1001,
        pw_gid=1001,
    )
    monkeypatch.setattr(module["pwd"], "getpwnam", lambda _: account)
    monkeypatch.setattr(module["os"], "chown", lambda *_: None)
    monkeypatch.setattr(module["os"], "lchown", lambda *_: None)
    calls = []

    def run(command, check):
        calls.append((command, check))
        Path(command[-1]).mkdir()

    monkeypatch.setattr(module["subprocess"], "run", run)

    spawner = SimpleNamespace(
        user=SimpleNamespace(name="example"), username_template="jupyter-{USERNAME}"
    )
    module["link_shared_workshop_env"](spawner)

    repo = account_home / "search-agent-study-group"
    assert calls == [
        (
            [
                "runuser",
                "-u",
                "jupyter-example",
                "--",
                "/opt/tljh/user/bin/gitpuller",
                "https://github.com/absurdwall/search-agent-study-group.git",
                "main",
                str(repo),
            ],
            True,
        )
    ]
    assert ensured == ["jupyter-example"]
    assert spawner.username_template == "jupyter-example"
    assert (repo / ".env").is_symlink()
    assert (repo / ".env").readlink() == Path("/srv/search-workshop/.env")
