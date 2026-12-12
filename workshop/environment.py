"""Friendly environment discovery for hosted and local workshop notebooks."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv
from urllib.parse import urlsplit


HOSTED_CATALOG_BASE_URL = "https://ecommerce-demo-api-222609509207.us-east1.run.app"


@dataclass(frozen=True)
class EnvironmentStatus:
    """The selected environment file and required workshop settings."""

    selected_path: Path | None
    missing: tuple[str, ...]
    values: dict[str, str]


class MissingWorkshopEnvironment(RuntimeError):
    """Raised with safe, actionable guidance when required settings are absent."""


def is_hosted_workshop() -> bool:
    """Return whether the process is an explicitly configured Hub session.

    A local checkout must not infer that it should use the workshop's hosted
    services merely because a machine-wide ``.env`` happens to be present.
    JupyterHub sets both ``JUPYTERHUB_USER`` and a service prefix for attendee
    kernels. The shared Hub env is another guard against treating an unrelated
    JupyterHub as the workshop. The explicit flag is useful for operator smoke
    tests that run outside a Hub kernel.
    """

    if os.getenv("PYDATA_HUB_MODE") == "1" or os.getenv("WORKSHOP_HOSTED_MODE") == "1":
        return True
    return bool(
        os.getenv("JUPYTERHUB_USER", "").strip()
        and (
            os.getenv("JUPYTERHUB_SERVICE_PREFIX", "").strip()
            and Path("/etc/skel/.env").is_file()
        )
    )


def is_loopback_url(value: str) -> bool:
    """Return whether a service URL is an HTTP(S) loopback URL."""

    parsed = urlsplit(value.rstrip("/"))
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc) and parsed.hostname in {
        "127.0.0.1", "localhost", "::1"
    }


def get_catalog_base_url() -> str:
    """Return the configured catalog base while preserving local precedence.

    An explicit ``ORDER_API_BASE_URL`` always wins over hosted-mode flags. In
    local mode it must be loopback; without it, fail closed rather than using
    the hosted catalog. Hosted mode retains the existing public service.
    """

    explicit = os.getenv("ORDER_API_BASE_URL", "").strip().rstrip("/")
    if explicit:
        if os.getenv("PYDATA_LOCAL_MODE") == "1" and not is_loopback_url(explicit):
            raise RuntimeError(
                "Local mode refuses the remote ORDER_API_BASE_URL. Start workshop/local.py."
            )
        return explicit
    if os.getenv("PYDATA_LOCAL_MODE") == "1":
        raise RuntimeError(
            "The local catalog is not configured. Start workshop/local.py "
            "or set ORDER_API_BASE_URL to a loopback URL."
        )
    if is_hosted_workshop():
        return HOSTED_CATALOG_BASE_URL
    raise RuntimeError(
        "The catalog is not configured. Start workshop/local.py or use a "
        "JupyterHub workshop kernel."
    )


def env_candidates(
    *,
    repository_root: Path,
    notebook_dir: Path | None = None,
    cwd: Path | None = None,
    home: Path | None = None,
    shared_env: Path = Path("/etc/skel/.env"),
    local_only: bool = False,
    local_env_file: Path | None = None,
) -> tuple[Path, ...]:
    """Return `.env` locations in the order used by workshop notebooks."""

    root = repository_root.resolve()
    working = (cwd or Path.cwd()).resolve()
    if local_only:
        # Local self-study deliberately excludes `.env`, `/etc/skel/.env`, and
        # the old search-agent study-group fallback.  A user can opt into a
        # different file explicitly through the launcher, but the default is
        # always the checkout's private `.env.local`.
        selected = (local_env_file or root / ".env.local").expanduser()
        candidates = [selected]
        working_local = working / ".env.local"
        if working_local != selected:
            candidates.append(working_local)
        return tuple(dict.fromkeys(path.resolve() for path in candidates))

    notebooks = (notebook_dir or root / "presentations/pydata-global-2026/notebooks").resolve()
    home_dir = (home or Path.home()).resolve()
    candidates = [
        working / ".env",
        *(parent / ".env" for parent in working.parents),
        notebooks / ".env",
        root / "notebooks" / ".env",
        root / ".env",
        *(parent / ".env" for parent in root.parents),
        home_dir / "search-agent-study-group" / ".env",
        shared_env,
    ]
    return tuple(dict.fromkeys(candidates))


def load_workshop_env(
    *,
    repository_root: Path,
    notebook_dir: Path | None = None,
    cwd: Path | None = None,
    home: Path | None = None,
    shared_env: Path = Path("/etc/skel/.env"),
    required: Iterable[str] = ("OPENROUTER_API_KEY",),
    local_only: bool = False,
    local_env_file: Path | None = None,
) -> EnvironmentStatus:
    """Load the first available `.env` without replacing kernel settings."""

    candidates = env_candidates(
        repository_root=repository_root,
        notebook_dir=notebook_dir,
        cwd=cwd,
        home=home,
        shared_env=shared_env,
        local_only=local_only,
        local_env_file=local_env_file,
    )
    selected = next((path for path in candidates if path.is_file()), None)
    if selected is not None:
        load_dotenv(selected, override=False)

    names = tuple(required)
    values = {name: os.getenv(name, "").strip() for name in names}
    missing = tuple(name for name, value in values.items() if not value)
    status = EnvironmentStatus(selected, missing, values)
    if missing:
        checked = "\n".join(f"  - {path}" for path in candidates)
        raise MissingWorkshopEnvironment(
            "Almost ready! Add the missing setting(s) "
            f"{', '.join(missing)} to one of these `.env` files:\n{checked}"
        )
    return status
