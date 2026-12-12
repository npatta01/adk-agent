from pathlib import Path

import pytest


def test_default_environment_requires_openrouter_without_a_google_key(
    tmp_path, monkeypatch
):
    from workshop.environment import load_workshop_env

    monkeypatch.setenv("OPENROUTER_API_KEY", "test-openrouter-key")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    status = load_workshop_env(
        repository_root=tmp_path / "repo",
        cwd=tmp_path,
        home=tmp_path / "home",
        shared_env=tmp_path / "missing.env",
    )

    assert status.missing == ()
    assert status.values == {"OPENROUTER_API_KEY": "test-openrouter-key"}


def test_env_candidates_end_with_hosted_jupyter_fallback(tmp_path):
    from workshop.environment import env_candidates

    repository = tmp_path / "repo"
    notebook_dir = repository / "notebooks"
    cwd = notebook_dir / "lesson"
    home = tmp_path / "home"
    shared = Path("/etc/skel/.env")

    candidates = env_candidates(
        repository_root=repository,
        notebook_dir=notebook_dir,
        cwd=cwd,
        home=home,
        shared_env=shared,
    )

    assert candidates[0] == cwd / ".env"
    assert notebook_dir / ".env" in candidates
    assert repository / ".env" in candidates
    assert home / "search-agent-study-group" / ".env" in candidates
    assert candidates[-1] == shared
    assert len(candidates) == len(set(candidates))


def test_local_environment_candidates_never_include_shared_or_parent_env(tmp_path):
    from workshop.environment import env_candidates

    repository = tmp_path / "repo"
    candidates = env_candidates(
        repository_root=repository,
        cwd=repository / "notebooks",
        home=tmp_path / "home",
        shared_env=tmp_path / "shared.env",
        local_only=True,
    )

    assert candidates == (repository / ".env.local", repository / "notebooks" / ".env.local")
    assert all(path.name == ".env.local" for path in candidates)


def test_local_environment_loads_only_local_file(tmp_path, monkeypatch):
    from workshop.environment import load_workshop_env

    repository = tmp_path / "repo"
    repository.mkdir()
    (repository / ".env").write_text("OPENROUTER_API_KEY=hosted-key\n", encoding="utf-8")
    (repository / ".env.local").write_text("OPENROUTER_API_KEY=local-key\n", encoding="utf-8")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    status = load_workshop_env(
        repository_root=repository,
        cwd=repository,
        shared_env=tmp_path / "shared.env",
        local_only=True,
    )

    assert status.selected_path == repository / ".env.local"
    assert status.values == {"OPENROUTER_API_KEY": "local-key"}


def test_unmarked_jupyterhub_user_is_not_hosted_mode(monkeypatch):
    from workshop.environment import is_hosted_workshop

    monkeypatch.setenv("JUPYTERHUB_USER", "unrelated-user")
    monkeypatch.delenv("JUPYTERHUB_SERVICE_PREFIX", raising=False)
    monkeypatch.delenv("PYDATA_HUB_MODE", raising=False)
    monkeypatch.delenv("WORKSHOP_HOSTED_MODE", raising=False)

    assert is_hosted_workshop() is False


def test_explicit_loopback_catalog_wins_over_hosted_flags(monkeypatch):
    from workshop.environment import get_catalog_base_url

    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.setenv("PYDATA_HUB_MODE", "1")
    monkeypatch.setenv("ORDER_API_BASE_URL", "http://127.0.0.1:46108")

    assert get_catalog_base_url() == "http://127.0.0.1:46108"


def test_local_catalog_refuses_stale_remote_url(monkeypatch):
    from workshop.environment import get_catalog_base_url

    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.setenv("ORDER_API_BASE_URL", "https://workshop.example")

    with pytest.raises(RuntimeError, match="remote ORDER_API_BASE_URL"):
        get_catalog_base_url()


def test_load_workshop_env_uses_first_file_without_overriding_kernel(
    tmp_path, monkeypatch
):
    from workshop.environment import load_workshop_env

    repository = tmp_path / "repo"
    notebook_dir = repository / "notebooks"
    notebook_dir.mkdir(parents=True)
    (notebook_dir / ".env").write_text(
        "GOOGLE_API_KEY=file-key\nPHOENIX_API_KEY=phoenix-key\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("GOOGLE_API_KEY", "kernel-key")
    monkeypatch.delenv("PHOENIX_API_KEY", raising=False)

    status = load_workshop_env(
        repository_root=repository,
        notebook_dir=notebook_dir,
        cwd=notebook_dir,
        home=tmp_path / "home",
        shared_env=tmp_path / "shared.env",
        required=("GOOGLE_API_KEY", "PHOENIX_API_KEY"),
    )

    assert status.selected_path == notebook_dir / ".env"
    assert status.missing == ()
    assert status.values["GOOGLE_API_KEY"] == "kernel-key"
    assert status.values["PHOENIX_API_KEY"] == "phoenix-key"


def test_load_workshop_env_error_lists_paths_not_secret_values(tmp_path):
    from workshop.environment import MissingWorkshopEnvironment, load_workshop_env

    secret = "do-not-print-this-secret"
    repository = tmp_path / "repo"
    repository.mkdir()
    env_file = repository / ".env"
    env_file.write_text(f"UNRELATED_SECRET={secret}\n", encoding="utf-8")

    with pytest.raises(MissingWorkshopEnvironment) as caught:
        load_workshop_env(
            repository_root=repository,
            notebook_dir=repository / "notebooks",
            cwd=repository,
            home=tmp_path / "home",
            shared_env=tmp_path / "shared.env",
            required=("GOOGLE_API_KEY",),
        )

    message = str(caught.value)
    assert "GOOGLE_API_KEY" in message
    assert str(env_file) in message
    assert secret not in message
