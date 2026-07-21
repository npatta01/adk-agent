"""Process-level regression coverage for production request telemetry."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time

import httpx


def _start_uvicorn(module: str, port: int) -> subprocess.Popen[str]:
    environment = {
        **os.environ,
        "BRIGHTDATA_API_KEY": "process-test-provider-key",
        "USE_MEMORY_STORE": "true",
        "PYTHONPATH": os.pathsep.join(("src", "tests")),
    }
    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            module,
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-access-log",
        ],
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def _wait_for_health(port: int) -> httpx.Response:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            return httpx.get(f"http://127.0.0.1:{port}/health", timeout=0.5)
        except httpx.TransportError:
            time.sleep(0.05)
    raise AssertionError("Uvicorn did not become ready")


def _unused_local_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


def test_uvicorn_emits_each_request_complete_once_as_json() -> None:
    port = _unused_local_port()
    process = _start_uvicorn("walmart_demo.app:app", port)
    try:
        response = _wait_for_health(port)
        assert response.status_code == 200
    finally:
        process.terminate()
        output, _ = process.communicate(timeout=10)

    request_lines = [line for line in output.splitlines() if "request_complete" in line]
    assert len(request_lines) == 1, output
    event = json.loads(request_lines[0])
    assert event["event"] == "request_complete"
    assert event["route"] == "/health"
    assert event["status"] == 200


def test_uvicorn_unexpected_error_is_sanitized_once_without_traceback() -> None:
    port = _unused_local_port()
    process = _start_uvicorn("uvicorn_failure_app:app", port)
    try:
        assert _wait_for_health(port).status_code == 200
        response = httpx.get(
            f"http://127.0.0.1:{port}/v1/products/search",
            params={"q": "table"},
            timeout=2,
        )
        assert response.status_code == 500
        assert response.json() == {
            "error": {
                "code": "internal_error",
                "message": "An unexpected internal error occurred.",
            }
        }
    finally:
        process.terminate()
        output, _ = process.communicate(timeout=10)

    assert "UVICORN-RAW-FAILURE-MARKER" not in output
    assert "Traceback" not in output
    assert "?q=table" not in output
    assert "process-test-demo-key" not in output
    assert sum("app_error" in line for line in output.splitlines()) == 1
    # One completion for readiness and one for the injected-failure request.
    assert sum("request_complete" in line for line in output.splitlines()) == 2

    json_events = []
    for line in output.splitlines():
        try:
            json_events.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    error_events = [event for event in json_events if event.get("event") == "app_error"]
    assert len(error_events) == 1, output
    assert error_events[0]["error_type"] == "RuntimeError"
    assert error_events[0]["route"] == "/v1/products/search"

    completed_events = [
        event
        for event in json_events
        if event.get("event") == "request_complete"
        and event.get("route") == "/v1/products/search"
    ]
    assert len(completed_events) == 1, output
    assert completed_events[0]["status"] == 500
