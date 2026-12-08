"""Launch the fixture catalog and JupyterLab for self-study."""

import argparse
import json
import os
from pathlib import Path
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
DEMO_QUERY = "55-inch 4K TV under $400"
DEMO_PRODUCT_ID = "14566603957"


def _local_port() -> int:
    with socket.socket() as listener:
        listener.bind((HOST, 0))
        return listener.getsockname()[1]


def _get_json(url: str) -> dict:
    with urlopen(url, timeout=3) as response:
        return json.load(response)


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check search and details without starting JupyterLab.")
    arguments = parser.parse_args()

    port = _local_port()
    base_url = f"http://{HOST}:{port}"
    with subprocess.Popen(
        ["uv", "run", "--no-dev", "--no-env-file", "--python", PYTHON,
         "uvicorn", "ecommerce_demo_api.app:app", "--host", HOST, "--port", str(port)],
        cwd=SERVICE,
        env={**os.environ, "PRODUCT_CATALOG_MODE": "fixture"},
        start_new_session=True,
    ) as catalog:
        try:
            _wait_for_catalog(catalog, base_url)
            if arguments.check:
                _check_catalog(base_url)
                return 0

            print(f"Saved workshop catalog · {base_url}/docs", flush=True)
            env_file = ROOT / ".env"
            env_args = ["--env-file", str(env_file)] if env_file.is_file() else ["--no-env-file"]
            return subprocess.call(
                ["uv", "run", "--python", PYTHON, *env_args,
                 "--with-requirements", "workshop/requirements.txt", "--with", "jupyterlab",
                 "jupyter", "lab", "--ip", HOST, "--no-browser",
                 f"--ServerApp.default_url=/lab/tree/{NOTEBOOKS}"],
                cwd=ROOT,
                env={
                    **os.environ,
                    "PYDATA_LOCAL_MODE": "1",
                    "ORDER_API_BASE_URL": base_url,
                    "MCP_ENDPOINT": f"{base_url}/mcp",
                    "MCP_CODE_ENDPOINT": f"{base_url}/mcp-code",
                },
            )
        except KeyboardInterrupt:
            return 130
        finally:
            if catalog.poll() is None:
                catalog.terminate()
                try:
                    catalog.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    catalog.kill()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from None
