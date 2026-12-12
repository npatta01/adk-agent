from pathlib import Path
from types import SimpleNamespace

import httpx


def test_setup_waits_for_new_phoenix_project(monkeypatch):
    notebook_dir = Path(__file__).resolve().parents[1] / "presentations/pydata-global-2026/notebooks"
    monkeypatch.syspath_prepend(str(notebook_dir))
    import notebook0_utils as utils

    monkeypatch.setenv("PHOENIX_COLLECTOR_ENDPOINT", "https://phoenix.example/v1/traces")
    monkeypatch.delenv("PHOENIX_API_KEY", raising=False)
    monkeypatch.setattr(utils, "setup_workshop", lambda _name: SimpleNamespace(project_name="fresh-attendee"))
    trace_id = "a" * 32
    request = httpx.Request("GET", "https://phoenix.example/v1/projects/fresh-attendee/spans")
    responses = iter([
        httpx.Response(404, request=request),
        httpx.Response(200, request=request, json={"data": [
            {"context": {"trace_id": trace_id}, "name": "notebook0-setup-check", "span_kind": "CHAIN"},
            {"context": {"trace_id": trace_id}, "name": "call_llm", "span_kind": "LLM"},
        ]}),
    ])
    waits = []

    def get(url, *, params, headers, timeout):
        assert url == str(request.url)
        assert params["trace_id"] == trace_id
        return next(responses)

    monkeypatch.setattr(utils.httpx, "get", get)
    monkeypatch.setattr(utils, "sleep", waits.append)
    result = SimpleNamespace(answer="Hello, workshop!", model_calls=1, trace_url=f"https://phoenix.example/redirects/traces/{trace_id}")
    utils.confirm_setup([utils.Product("tv", "55-inch TV", 300)], result)
    assert waits == [2]


def test_notebook0_catalog_uses_shared_local_endpoint_guard(monkeypatch):
    notebook_dir = Path(__file__).resolve().parents[1] / "presentations/pydata-global-2026/notebooks"
    monkeypatch.syspath_prepend(str(notebook_dir))
    import notebook0_utils as utils

    monkeypatch.setenv("PYDATA_LOCAL_MODE", "1")
    monkeypatch.setenv("ORDER_API_BASE_URL", "http://127.0.0.1:46108")
    assert utils.get_catalog_service().base_url == "http://127.0.0.1:46108"

    monkeypatch.setenv("ORDER_API_BASE_URL", "https://workshop.example")
    try:
        utils.get_catalog_service()
    except RuntimeError as error:
        assert "remote ORDER_API_BASE_URL" in str(error)
    else:
        raise AssertionError("Notebook 0 accepted a remote catalog in local mode")
