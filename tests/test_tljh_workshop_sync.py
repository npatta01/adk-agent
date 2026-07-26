from pathlib import Path
from types import SimpleNamespace
import runpy
import sys
import types


CONFIG = Path(__file__).parents[1] / "infra" / "tljh-gcp" / "shared-workshop-env.py"


def test_pre_spawn_syncs_repo_as_user_and_links_shared_env(tmp_path, monkeypatch):
    config = SimpleNamespace(Spawner=SimpleNamespace(), JupyterHub=SimpleNamespace())
    ensured = []
    fake_user_module = SimpleNamespace(ensure_user=ensured.append)
    fake_tljh_module = SimpleNamespace(user=fake_user_module)
    fake_spawner_module = SimpleNamespace(
        generate_system_username=lambda username: username
    )
    fake_auth_module = types.ModuleType("oauthenticator.generic")

    fake_auth_module.GenericOAuthenticator = object
    monkeypatch.setitem(
        sys.modules, "oauthenticator", types.ModuleType("oauthenticator")
    )
    monkeypatch.setitem(sys.modules, "oauthenticator.generic", fake_auth_module)
    monkeypatch.setitem(sys.modules, "tljh", fake_tljh_module)
    monkeypatch.setitem(
        sys.modules, "tljh.user_creating_spawner", fake_spawner_module
    )
    module = runpy.run_path(str(CONFIG), init_globals={"c": config})
    assert config.Spawner.pre_spawn_hook is module["link_shared_workshop_env"]
    assert config.JupyterHub.authenticator_class is module["WorkshopAuthenticator"]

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


def test_delete_user_removes_generated_account_and_home(monkeypatch):
    config = SimpleNamespace(Spawner=SimpleNamespace(), JupyterHub=SimpleNamespace())
    fake_user_module = SimpleNamespace(ensure_user=lambda _: None)
    fake_tljh_module = SimpleNamespace(user=fake_user_module)
    fake_spawner_module = SimpleNamespace(
        generate_system_username=lambda username: username
    )
    fake_auth_module = types.ModuleType("oauthenticator.generic")

    class FakeGenericAuthenticator:
        deleted = []

        def delete_user(self, user):
            self.deleted.append(user.name)

    fake_auth_module.GenericOAuthenticator = FakeGenericAuthenticator
    monkeypatch.setitem(sys.modules, "tljh", fake_tljh_module)
    monkeypatch.setitem(
        sys.modules, "tljh.user_creating_spawner", fake_spawner_module
    )
    monkeypatch.setitem(
        sys.modules, "oauthenticator", types.ModuleType("oauthenticator")
    )
    monkeypatch.setitem(sys.modules, "oauthenticator.generic", fake_auth_module)
    module = runpy.run_path(str(CONFIG), init_globals={"c": config})

    account = SimpleNamespace(
        pw_name="jupyter-example",
        pw_dir="/home/jupyter-example",
    )
    monkeypatch.setattr(module["pwd"], "getpwnam", lambda _: account)
    calls = []
    monkeypatch.setattr(
        module["subprocess"],
        "run",
        lambda command, check: calls.append((command, check)),
    )

    authenticator = module["WorkshopAuthenticator"]()
    authenticator.delete_user(SimpleNamespace(name="example"))

    assert authenticator.deleted == ["example"]
    assert calls == [(["userdel", "--remove", "jupyter-example"], True)]
