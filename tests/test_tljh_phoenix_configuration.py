"""Guard the operator update path; all credentials here are synthetic test values."""
import importlib.util
import json
from pathlib import Path

import pytest


@pytest.fixture
def configuration():
    path = Path(__file__).resolve().parents[1] / "infra/tljh-gcp/configure_phoenix.py"
    spec = importlib.util.spec_from_file_location("configure_phoenix", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_merge_changes_only_phoenix_assignments_and_preserves_unrelated_values(configuration):
    existing = '# Keep the model settings\nOPENROUTER_API_KEY="existing-model-key"\nPHOENIX_API_KEY="old-key"\nLANGFUSE_SECRET_KEY="unrelated-key"\n'
    settings = {"PHOENIX_API_KEY": "new-member-key", "PHOENIX_BASE_URL": "https://phoenix.example"}
    updated = configuration.merge_settings(existing, settings)

    assert '# Keep the model settings\nOPENROUTER_API_KEY="existing-model-key"\n' in updated
    assert 'LANGFUSE_SECRET_KEY="unrelated-key"\n' in updated
    assert 'PHOENIX_API_KEY="new-member-key"\n' in updated
    assert 'PHOENIX_BASE_URL="https://phoenix.example"\n' in updated
    assert "old-key" not in updated


def test_merge_removes_duplicate_phoenix_assignments(configuration):
    updated = configuration.merge_settings('export PHOENIX_API_KEY="old"\nPHOENIX_API_KEY=older\n', {"PHOENIX_API_KEY": "new"})
    assert updated.count("PHOENIX_API_KEY=") == 1


def test_operator_rejects_remote_http_before_sending_credentials(configuration, monkeypatch):
    monkeypatch.setenv("PHOENIX_BASE_URL", "http://remote.example")
    monkeypatch.setenv("PHOENIX_API_KEY", "test-member-key")
    monkeypatch.setattr(configuration, "urlopen", lambda *a, **k: pytest.fail("Credentials must not be sent"))
    with pytest.raises(ValueError, match="HTTPS"):
        configuration.validated_settings()


def test_operator_accepts_only_member_writer_identity(configuration, monkeypatch):
    monkeypatch.setenv("PHOENIX_BASE_URL", "https://phoenix.example")
    monkeypatch.setenv("PHOENIX_API_KEY", "test-member-key")

    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self): return json.dumps({"data": {"role": "ADMIN"}}).encode()

    monkeypatch.setattr(configuration, "urlopen", lambda *a, **k: Response())
    with pytest.raises(ValueError, match="MEMBER"):
        configuration.validated_settings()


def test_member_settings_keep_api_key_out_of_url(configuration, monkeypatch):
    monkeypatch.setenv("PHOENIX_BASE_URL", "https://phoenix.example/")
    monkeypatch.setenv("PHOENIX_API_KEY", "test-member-key")
    requests = []

    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self): return json.dumps({"data": {"role": "MEMBER"}}).encode()

    def open_request(request, **kwargs):
        requests.append(request)
        return Response()

    monkeypatch.setattr(configuration, "urlopen", open_request)
    settings = configuration.validated_settings()

    assert requests[0].full_url == "https://phoenix.example/v1/user"
    assert requests[0].get_header("Authorization") == "Bearer test-member-key"
    assert settings["PHOENIX_COLLECTOR_ENDPOINT"] == "https://phoenix.example/v1/traces"
    assert settings["PHOENIX_UI_URL"] == "https://phoenix.example"
    assert settings["PHOENIX_API_KEY"] == "test-member-key"


def test_authenticated_probe_does_not_follow_redirects(configuration):
    from urllib.request import Request
    handler = configuration.NoCredentialRedirect()
    request = Request("https://phoenix.example/v1/user", headers={"Authorization": "Bearer test-member-key"})

    assert handler.redirect_request(request, None, 302, "Found", {}, "https://other.example/") is None
