#!/usr/bin/env python3
"""Install only Phoenix MEMBER settings on an existing TLJH host via IAP stdin.

Run through the operator's existing SOPS exec-env workflow. --dry-run authenticates
the writer and inspects the destination without changing files or restarting users.
"""
import argparse
import grp
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import uuid

DEFAULT_BASE = "https://phoenix.np-training.dev"


class NoCredentialRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


urlopen = build_opener(NoCredentialRedirect()).open


def merge_settings(existing, settings):
    remaining = dict(settings)
    lines = []
    for line in existing.splitlines(keepends=True):
        assignment = re.match(r"^\s*(?:export\s+)?([A-Z_]+)\s*=", line)
        name = assignment.group(1) if assignment else None
        if name in settings:
            if name in remaining:
                lines.append(f"{name}={json.dumps(remaining.pop(name))}\n")
        else:
            lines.append(line)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    lines.extend(f"{name}={json.dumps(value)}\n" for name, value in remaining.items())
    return "".join(lines)


def validated_settings():
    base = (os.getenv("PHOENIX_BASE_URL", "").strip() or DEFAULT_BASE).rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("PHOENIX_BASE_URL must be an HTTPS URL without credentials, query or fragment")
    key = os.getenv("PHOENIX_API_KEY", "").strip()
    if not key or "\n" in key or "\r" in key:
        raise ValueError("Supply the dedicated PHOENIX_API_KEY through SOPS")
    request = Request(base + "/v1/user", headers={"Authorization": "Bearer " + key})
    try:
        with urlopen(request, timeout=20) as response:
            identity = json.load(response)["data"]
    except HTTPError as error:
        raise ValueError(f"Phoenix writer authentication failed (HTTP {error.code})") from None
    if identity.get("role") != "MEMBER":
        raise ValueError("Use a dedicated MEMBER writer key; do not distribute an ADMIN, SYSTEM or VIEWER credential")
    return {"PHOENIX_BASE_URL": base, "PHOENIX_COLLECTOR_ENDPOINT": base + "/v1/traces",
            "PHOENIX_UI_URL": base, "PHOENIX_API_KEY": key}


def apply_remote(settings, *, dry_run):
    if os.geteuid() != 0:
        raise RuntimeError("The remote update requires root")
    expected = {"PHOENIX_BASE_URL", "PHOENIX_COLLECTOR_ENDPOINT", "PHOENIX_UI_URL", "PHOENIX_API_KEY"}
    if set(settings) != expected or any("\n" in v or "\r" in v for v in settings.values()):
        raise ValueError("Unexpected Phoenix settings")
    target = Path("/srv/search-workshop/.env")
    for parent in (target.parent, target):
        info = parent.lstat()
        if parent.is_symlink() or info.st_uid != 0 or info.st_mode & 0o022:
            raise RuntimeError("Shared environment must be root-controlled and not a symlink")
    if not stat.S_ISREG(target.stat().st_mode):
        raise RuntimeError("Shared environment is not a regular file")
    group = grp.getgrnam("jupyterhub-users").gr_gid
    existing = target.read_text()
    updated = merge_settings(existing, settings)
    result = {"target": str(target), "phoenix_url": settings["PHOENIX_BASE_URL"],
              "updated_keys": sorted(settings), "writer_role": "MEMBER", "dry_run": dry_run,
              "shared_packages_changed": False, "users_restarted": False}
    if dry_run:
        return result
    backup = target.with_name(".env.before-phoenix-" + uuid.uuid4().hex[:12])
    descriptor = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        stream.write(existing)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, prefix=".env.phoenix-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        os.chown(temporary, 0, group)
        temporary.chmod(0o640)
        temporary.replace(target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    result["root_only_backup"] = str(backup)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="np-public-training")
    parser.add_argument("--instance", default="tljh")
    parser.add_argument("--zone", default="us-east4-c")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--remote", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.remote:
        print(json.dumps(apply_remote(json.load(sys.stdin), dry_run=args.dry_run)))
        return
    settings = validated_settings()
    command = "sudo -n python3 -c " + shlex.quote(Path(__file__).read_text()) + " --remote"
    if args.dry_run:
        command += " --dry-run"
    result = subprocess.run(["gcloud", "compute", "ssh", args.instance, "--project=" + args.project,
        "--zone=" + args.zone, "--tunnel-through-iap", "--quiet", "--command", command],
        input=json.dumps(settings), text=True, capture_output=True)
    output = (result.stdout + result.stderr).replace(settings["PHOENIX_API_KEY"], "[REDACTED]")
    print(output, end="")
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Native errors are intentionally reduced to type; no remote body/env dump.
        print(f"Phoenix configuration failed: {type(error).__name__}. Check the supplied settings and IAP/root access.", file=sys.stderr)
        raise SystemExit(1)
