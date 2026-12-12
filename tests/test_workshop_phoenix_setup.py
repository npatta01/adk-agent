"""Phoenix endpoint/auth regression checks; no model or telemetry calls."""
from types import SimpleNamespace

import pytest


@pytest.fixture
def phoenix_setup(monkeypatch, tmp_path):
    import workshop.runtime as runtime
    import phoenix.otel
    from openinference.instrumentation.google_adk import GoogleADKInstrumentor
    from workshop.environment import load_workshop_env

    monkeypatch.setattr(runtime, "_runtime_state", None)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-openrouter-key")
    monkeypatch.setenv("PHOENIX_API_KEY", "test-member-key")
    monkeypatch.setenv("JUPYTERHUB_USER", "learner-a")
    monkeypatch.setenv("PYDATA_HUB_MODE", "1")
    for name in ("PHOENIX_BASE_URL", "PHOENIX_COLLECTOR_ENDPOINT", "PHOENIX_UI_URL"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(runtime, "load_workshop_env", lambda **kwargs: load_workshop_env(
        repository_root=tmp_path / "repo", cwd=tmp_path, home=tmp_path / "home",
        shared_env=tmp_path / "missing.env", required=kwargs.get("required", ("OPENROUTER_API_KEY",)),
    ))
    calls = []
    monkeypatch.setattr(phoenix.otel, "register", lambda **kwargs: calls.append(kwargs) or SimpleNamespace())
    monkeypatch.setattr(GoogleADKInstrumentor, "instrument", lambda *args, **kwargs: None)
    return runtime, calls


def test_default_phoenix_uses_authenticated_https_collector_and_separate_ui(phoenix_setup, capsys):
    runtime, calls = phoenix_setup
    configured = runtime.setup_workshop("phoenix-config")

    assert configured.phoenix_url == "https://phoenix.np-training.dev"
    assert calls[0]["endpoint"] == "https://phoenix.np-training.dev/v1/traces"
    assert calls[0]["protocol"] == "http/protobuf"
    assert calls[0]["project_name"] == "learner-a"
    assert "test-member-key" not in capsys.readouterr().out


def test_phoenix_overrides_keep_viewer_separate_from_ingestion(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PHOENIX_BASE_URL", "https://other.example/phoenix")
    configured = runtime.setup_workshop("phoenix-config")

    assert configured.phoenix_url == "https://other.example/phoenix"
    assert calls[0]["endpoint"] == "https://other.example/phoenix/v1/traces"


def test_explicit_collector_ui_overrides_are_preserved(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "http://127.0.0.1:6006/v1/traces")
    monkeypatch.setenv("PHOENIX_UI_URL", "http://127.0.0.1:6006")
    configured = runtime.setup_workshop("phoenix-config")

    assert configured.phoenix_url == "http://127.0.0.1:6006"
    assert calls[0]["endpoint"] == "http://127.0.0.1:6006/v1/traces"


def test_missing_member_key_fails_before_tracing_registration(phoenix_setup, monkeypatch):
    from workshop.environment import MissingWorkshopEnvironment
    runtime, calls = phoenix_setup
    monkeypatch.delenv("PHOENIX_API_KEY")

    with pytest.raises(MissingWorkshopEnvironment, match="PHOENIX_API_KEY"):
        runtime.setup_workshop("phoenix-config")
    assert not calls


def test_retired_cloud_endpoint_fails_before_tracing_registration(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "https://app.phoenix.arize.com/s/old/v1/traces")

    with pytest.raises(ValueError, match="old Phoenix Cloud endpoint"):
        runtime.setup_workshop("phoenix-config")
    assert not calls


def test_collector_only_override_derives_its_ui(phoenix_setup, monkeypatch):
    runtime, _ = phoenix_setup
    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "http://127.0.0.1:6006/v1/traces")

    assert runtime.setup_workshop("phoenix-config").phoenix_url == "http://127.0.0.1:6006"


def test_local_model_always_uses_loopback_phoenix_without_a_key(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.delenv("PHOENIX_API_KEY")

    configured = runtime.setup_workshop("local-model")

    assert configured.model is not None
    assert configured.tracer_provider is not None
    assert configured.phoenix_url == "http://127.0.0.1:6006"
    assert calls[0]["api_key"] is None
    assert calls[0]["endpoint"] == "http://127.0.0.1:6006/v1/traces"


def test_local_phoenix_can_use_a_loopback_collector_without_a_key(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.delenv("PHOENIX_API_KEY")
    monkeypatch.setenv("PHOENIX_BASE_URL", "http://127.0.0.1:6006")

    configured = runtime.setup_workshop("local-model")

    assert configured.phoenix_url == "http://127.0.0.1:6006"
    assert calls[0]["api_key"] is None
    assert calls[0]["endpoint"] == "http://127.0.0.1:6006/v1/traces"


def test_local_mode_rejects_stale_remote_service_urls(phoenix_setup, monkeypatch):
    runtime, calls = phoenix_setup
    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.delenv("PHOENIX_API_KEY")
    monkeypatch.setenv("ORDER_API_BASE_URL", "https://ecommerce-demo-api.example")

    with pytest.raises(ValueError, match="remote ORDER_API_BASE_URL"):
        runtime.setup_workshop("local-model")
    assert calls == []
