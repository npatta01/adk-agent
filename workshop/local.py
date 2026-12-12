"""Launch a self-contained local workshop: Phoenix, catalog, and JupyterLab."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
from time import monotonic, sleep
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
SERVICE = ROOT / "services" / "ecommerce-demo-api"
NOTEBOOKS = "presentations/pydata-global-2026/notebooks"
HOST = "127.0.0.1"
PYTHON = "3.12"
PHOENIX_REQUIREMENTS = ROOT / "workshop" / "requirements-local.txt"
PHOENIX_DATA_DIR = ROOT / ".local" / "phoenix"
PHOENIX_DATABASE = PHOENIX_DATA_DIR / "phoenix.db"
DEFAULT_LOCAL_ENV = ROOT / ".env.local"
DEMO_QUERY = "55-inch 4K TV under $400"
DEMO_PRODUCT_ID = "14566603957"

LOCAL_ENV_KEYS = frozenset({"OPENROUTER_API_KEY", "OPENROUTER_MODEL"})
REMOTE_ENV_KEYS = frozenset(
    {
        "PHOENIX_API_KEY",
        "PHOENIX_BASE_URL",
        "PHOENIX_COLLECTOR_ENDPOINT",
        "PHOENIX_UI_URL",
        "ORDER_API_BASE_URL",
        "MCP_ENDPOINT",
        "MCP_CODE_ENDPOINT",
        "LANGFUSE_PUBLIC_KEY",
        "LANGFUSE_SECRET_KEY",
        "LANGFUSE_BASE_URL",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OTEL_EXPORTER_OTLP_HEADERS",
        "OPENAI_API_BASE",
        "OPENAI_BASE_URL",
        "LITELLM_API_BASE",
        "GOOGLE_API_KEY",
        "LANGCHAIN_ENDPOINT",
        "LANGCHAIN_API_KEY",
        "LANGSMITH_ENDPOINT",
        "LANGSMITH_API_KEY",
        "WANDB_BASE_URL",
        "WANDB_API_KEY",
        "BRIGHTDATA_API_KEY",
    }
)


def _local_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind((HOST, 0))
        return listener.getsockname()[1]


def _port_available(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        try:
            listener.bind((HOST, port))
        except OSError:
            return False
    return True


def _choose_phoenix_port(requested: int) -> int:
    """Choose an owned port instead of probing an unrelated Phoenix server."""

    return requested if _port_available(requested) else _local_port()


def _read_local_env(path: Path) -> dict[str, str]:
    """Read the tiny key/value subset needed before uv installs packages."""

    if not path.is_file():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, separator, value = line.partition("=")
        if not separator or name.strip() not in LOCAL_ENV_KEYS:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        values[name.strip()] = value
    return values


def _sanitized_environment(
    settings: dict[str, str], *, openrouter_key: str | None = None,
) -> dict[str, str]:
    """Build a child environment with only local service routes."""

    child = {key: value for key, value in os.environ.items() if key not in REMOTE_ENV_KEYS}
    for key in LOCAL_ENV_KEYS:
        child.pop(key, None)
    child.update({key: value for key, value in settings.items() if key in LOCAL_ENV_KEYS})
    if openrouter_key:
        child["OPENROUTER_API_KEY"] = openrouter_key
    return child


def _local_environment(
    settings: dict[str, str], *, phoenix_url: str, catalog_url: str,
) -> dict[str, str]:
    child = _sanitized_environment(
        settings,
        openrouter_key=settings.get("OPENROUTER_API_KEY")
        or os.getenv("OPENROUTER_API_KEY", "").strip(),
    )
    child.update(
        {
            "PYDATA_LOCAL_MODE": "1",
            "LITELLM_LOCAL_MODEL_COST_MAP": "True",
            "JUPYTER_PREFER_ENV_PATH": "1",
            "PYDATA_LOCAL_PHOENIX_URL": phoenix_url,
            "PHOENIX_BASE_URL": phoenix_url,
            "PHOENIX_COLLECTOR_ENDPOINT": f"{phoenix_url}/v1/traces",
            "PHOENIX_UI_URL": phoenix_url,
            "ORDER_API_BASE_URL": catalog_url,
            "MCP_ENDPOINT": f"{catalog_url}/mcp",
            "MCP_CODE_ENDPOINT": f"{catalog_url}/mcp-code",
        }
    )
    return child


def _phoenix_environment() -> dict[str, str]:
    """Give the local Phoenix server an isolated, offline-only configuration."""

    PHOENIX_DATA_DIR.mkdir(parents=True, exist_ok=True)
    child = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("PHOENIX_", "OTEL_", "LANGCHAIN_", "LANGSMITH_"))
        and not key.startswith("POSTGRES_")
        and key
        not in {
            "CLIENT_HEADERS", "DATABASE_URL", "OPENROUTER_API_KEY",
            "GOOGLE_API_KEY", "OPENAI_API_BASE", "OPENAI_BASE_URL",
            "LITELLM_API_BASE", "WANDB_BASE_URL", "WANDB_API_KEY",
            "BRIGHTDATA_API_KEY",
        }
    }
    child.update(
        {
            "PHOENIX_HOST": HOST,
            "PHOENIX_PORT": "6006",
            "PHOENIX_GRPC_PORT": "0",
            "PHOENIX_TELEMETRY_ENABLED": "false",
            "PHOENIX_ALLOW_EXTERNAL_RESOURCES": "false",
            "PHOENIX_SQL_DATABASE_URL": f"sqlite:///{PHOENIX_DATABASE}",
            "PHOENIX_WORKING_DIR": str(PHOENIX_DATA_DIR),
        }
    )
    return child


def _get_json(url: str) -> dict:
    with urlopen(url, timeout=3) as response:
        return json.load(response)


def _wait_for_http(process: subprocess.Popen, url: str, label: str) -> None:
    deadline = monotonic() + 180
    last_error: Exception | None = None
    while monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"The local {label} exited with status {process.returncode}.")
        try:
            with urlopen(url, timeout=3) as response:
                if 200 <= response.status < 500:
                    return
        except (URLError, TimeoutError, OSError) as error:
            last_error = error
        sleep(0.25)
    detail = f" ({last_error})" if last_error else ""
    raise RuntimeError(f"The local {label} did not start within three minutes{detail}.")


def _wait_for_catalog(process: subprocess.Popen, base_url: str) -> None:
    deadline = monotonic() + 180
    while monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"The local catalog exited with status {process.returncode}.")
        try:
            if _get_json(f"{base_url}/health")["status"] == "ok":
                return
        except (URLError, TimeoutError, ValueError, KeyError):
            pass
        sleep(0.25)
    raise RuntimeError("The local catalog did not start within three minutes.")


def _check_catalog(base_url: str) -> None:
    search = _get_json(f"{base_url}/v1/products/search?{urlencode({'q': DEMO_QUERY})}")
    if DEMO_PRODUCT_ID not in {product["product_id"] for product in search["products"]}:
        raise RuntimeError("The catalog did not return the saved TV used in the workshop comparison.")
    detail = _get_json(f"{base_url}/v1/products/{DEMO_PRODUCT_ID}")
    if detail["product_id"] != DEMO_PRODUCT_ID:
        raise RuntimeError("The product detail response did not match the search result.")
    print(f"Fixture catalog ready. {DEMO_QUERY} returned {search['count']} products.")
    print(f"Verified product details for {detail['name']}.")


def _stop_process(process: subprocess.Popen | None) -> None:
    """Stop one process and its uv-spawned children when possible."""

    if process is None or process.poll() is not None:
        return
    process_group = getattr(process, "pid", None)
    try:
        if process_group:
            os.killpg(process_group, signal.SIGTERM)
        else:
            process.terminate()
    except (AttributeError, OSError, ProcessLookupError):
        try:
            process.terminate()
        except (AttributeError, OSError, ProcessLookupError):
            return
    try:
        process.wait(timeout=10)
    except (subprocess.TimeoutExpired, TimeoutError):
        try:
            if process_group:
                os.killpg(process_group, signal.SIGKILL)
            else:
                process.kill()
        except (AttributeError, OSError, ProcessLookupError):
            try:
                process.kill()
            except (AttributeError, OSError, ProcessLookupError):
                return
        try:
            process.wait(timeout=5)
        except (subprocess.TimeoutExpired, TimeoutError):
            pass


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true",
        help="Check the fixture catalog without starting Phoenix or JupyterLab.",
    )
    parser.add_argument(
        "--env-file", type=Path, default=DEFAULT_LOCAL_ENV,
        help="Private local env file (default: .env.local; `.env` is refused).",
    )
    parser.add_argument(
        "--phoenix-port", type=int, default=6006,
        help="Loopback Phoenix port (default: 6006).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    env_file = arguments.env_file.expanduser().resolve()
    if env_file.name == ".env":
        print(
            "Refusing the shared `.env`; put your own OpenRouter key in `.env.local` "
            "or pass an explicitly named local env file with --env-file.",
            file=sys.stderr,
        )
        return 2
    if not 1 <= arguments.phoenix_port <= 65535:
        print("--phoenix-port must be between 1 and 65535.", file=sys.stderr)
        return 2

    settings: dict[str, str] = {}
    if not arguments.check:
        settings = _read_local_env(env_file)
        openrouter_key = settings.get("OPENROUTER_API_KEY", "").strip() or os.getenv(
            "OPENROUTER_API_KEY", ""
        ).strip()
        if not openrouter_key:
            print(
                "Local self-study needs your own OpenRouter key. Copy `.env.example` "
                "to `.env.local`, set OPENROUTER_API_KEY, and rerun workshop/local.py. "
                "No Phoenix or Jupyter process was started.",
                file=sys.stderr,
            )
            return 2
        settings["OPENROUTER_API_KEY"] = openrouter_key

    catalog_port = _local_port()
    catalog_url = f"http://{HOST}:{catalog_port}"
    catalog_env = _sanitized_environment({}, openrouter_key=None)
    catalog_env["PRODUCT_CATALOG_MODE"] = "fixture"
    catalog_env["FASTMCP_CHECK_FOR_UPDATES"] = "off"

    catalog: subprocess.Popen | None = None
    phoenix: subprocess.Popen | None = None
    jupyter: subprocess.Popen | None = None
    try:
        catalog = subprocess.Popen(
            [
                "uv", "run", "--no-dev", "--no-env-file", "--python", PYTHON,
                "uvicorn", "ecommerce_demo_api.app:app", "--host", HOST,
                "--port", str(catalog_port),
            ],
            cwd=SERVICE,
            env=catalog_env,
            start_new_session=True,
        )
        _wait_for_catalog(catalog, catalog_url)
        if arguments.check:
            _check_catalog(catalog_url)
            return 0

        phoenix_port = _choose_phoenix_port(arguments.phoenix_port)
        phoenix_url = f"http://{HOST}:{phoenix_port}"
        phoenix = subprocess.Popen(
            [
                "uv", "run", "--no-project", "--no-env-file", "--python", PYTHON,
                "--with-requirements", str(PHOENIX_REQUIREMENTS),
                "python", "-m", "phoenix.server.main", "serve",
            ],
            cwd=ROOT,
            env={**_phoenix_environment(), "PHOENIX_PORT": str(phoenix_port)},
            start_new_session=True,
        )
        _wait_for_http(phoenix, f"{phoenix_url}/healthz", "Phoenix")

        local_env = _local_environment(settings, phoenix_url=phoenix_url, catalog_url=catalog_url)
        jupyter_port = _local_port()
        print(f"Local Phoenix · {phoenix_url}", flush=True)
        print(f"Local catalog · {catalog_url}/docs", flush=True)
        print(
            f"JupyterLab · http://{HOST}:{jupyter_port}/lab/tree/{NOTEBOOKS} "
            f"(Python {PYTHON} kernel; use the token URL printed below)",
            flush=True,
        )
        jupyter = subprocess.Popen(
            [
                "uv", "run", "--no-project", "--no-env-file", "--python", PYTHON,
                "--with-requirements", "workshop/requirements.txt",
                "--with", "jupyterlab",
                "python", "-m", "jupyter", "lab", "--ip", HOST, "--no-browser",
                f"--ServerApp.port={jupyter_port}",
                f"--ServerApp.default_url=/lab/tree/{NOTEBOOKS}",
            ],
            cwd=ROOT,
            env=local_env,
            start_new_session=True,
        )
        return jupyter.wait()
    except KeyboardInterrupt:
        return 130
    finally:
        _stop_process(jupyter)
        _stop_process(phoenix)
        _stop_process(catalog)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from None
