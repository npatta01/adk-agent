from fnmatch import fnmatch
import json
import os
from pathlib import Path
import shlex
import subprocess

import pytest


SERVICE_ROOT = Path(__file__).resolve().parents[1]


def _active_dockerfile_copy_sources(dockerfile: str) -> list[str]:
    logical_lines = []
    continued = ""
    for line in dockerfile.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        continued += stripped
        if continued.endswith("\\"):
            continued = f"{continued[:-1]} "
            continue
        logical_lines.append(continued)
        continued = ""

    sources = []
    for line in logical_lines:
        instruction, separator, arguments = line.partition(" ")
        if not separator or instruction.casefold() != "copy":
            continue
        words = shlex.split(arguments)
        while words and words[0].startswith("--"):
            option = words.pop(0)
            arguments = arguments.lstrip()[len(option) :].lstrip()
        paths = json.loads(arguments) if arguments.startswith("[") else words
        sources.extend(paths[:-1])
    return sources


@pytest.mark.parametrize(
    "filename",
    (
        "__init__.py",
        "app.py",
        "data/animal_facts.jsonl",
        "data/fixture_catalog.json",
        "data/orders.json",
        "data/recorded_catalog_cache.json",
        "data/recorded_catalog_details.json",
    ),
)
def test_dockerfile_packages_service_files(filename):
    dockerfile = (SERVICE_ROOT / "Dockerfile").read_text()
    copy_sources = _active_dockerfile_copy_sources(dockerfile)
    file_path = Path("ecommerce_demo_api") / filename

    assert (SERVICE_ROOT / file_path).is_file()
    assert any(
        Path(source) in file_path.parents or fnmatch(file_path.as_posix(), source)
        for source in copy_sources
    )


def test_dockerfile_packaging_check_ignores_commented_copy_instructions():
    dockerfile = "# COPY *.py orders.json animal_facts.jsonl ./\n"

    assert _active_dockerfile_copy_sources(dockerfile) == []


@pytest.mark.parametrize(
    ("dockerfile", "expected_sources"),
    [
        ("COPY animal_facts.jsonl /app/\n", ["animal_facts.jsonl"]),
        ('COPY ["animal_facts.jsonl", "/app/"]\n', ["animal_facts.jsonl"]),
        ("COPY --chown=app *.py \\\n             animal_facts.jsonl /app/\n", ["*.py", "animal_facts.jsonl"]),
    ],
)
def test_dockerfile_packaging_check_accepts_active_copy_layouts(
    dockerfile, expected_sources
):
    assert _active_dockerfile_copy_sources(dockerfile) == expected_sources


def _run_deploy_with_fake_commands(tmp_path, build_digest):
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    call_log = tmp_path / "calls.log"
    rendered_service = tmp_path / "rendered-service.yaml"

    fake_gcloud = fake_bin / "gcloud"
    fake_gcloud.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "${FAKE_CALL_LOG}"
if [[ "$1 $2" == "builds submit" ]]; then
  [[ -f Dockerfile && -d ecommerce_demo_api && "${@: -1}" == "." ]]
  printf '%s\\n' "${FAKE_BUILD_ID}"
elif [[ "$1 $2 $3" == "builds describe ${FAKE_BUILD_ID}" ]]; then
  printf '%s\\n' "${FAKE_BUILD_DIGEST}"
elif [[ "$1 $2 $3" == "run services replace" ]]; then
  cp "$4" "${FAKE_RENDERED_SERVICE}"
fi
"""
    )
    fake_gcloud.chmod(0o755)

    fake_sops = fake_bin / "sops"
    fake_sops.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
printf 'sops %s\\n' "$*" >> "${FAKE_CALL_LOG}"
[[ "$1" == "exec-env" && -f "$2" ]]
envsubst() {
  [[ "$(cat)" == *'${IMAGE}'* ]] || return 1
  printf 'image: %s\\n' "${IMAGE}"
}
export -f envsubst
bash -c "$3"
"""
    )
    fake_sops.chmod(0o755)

    env = {
        **os.environ,
        "PATH": f"{fake_bin}:{os.environ['PATH']}",
        "PROJECT_ID": "test-project",
        "REGION": "test-region",
        "SERVICE": "test-service",
        "FAKE_BUILD_ID": "build-123",
        "FAKE_BUILD_DIGEST": build_digest,
        "FAKE_CALL_LOG": str(call_log),
        "FAKE_RENDERED_SERVICE": str(rendered_service),
    }
    result = subprocess.run(
        [str(SERVICE_ROOT / "deploy" / "cloud-run.sh")],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    calls = call_log.read_text() if call_log.exists() else ""
    return result, calls, rendered_service


def test_deploy_script_pins_the_digest_from_its_cloud_build(tmp_path):
    digest = f"sha256:{'a' * 64}"

    result, calls, rendered_service = _run_deploy_with_fake_commands(
        tmp_path, digest
    )

    assert result.returncode == 0, result.stderr
    assert "builds submit" in calls
    assert "--suppress-logs" in calls
    assert "--format=value(id)" in calls
    assert "builds describe build-123" in calls
    assert "--format=value(results.images[0].digest)" in calls
    assert "artifacts docker images describe" not in calls
    assert rendered_service.read_text() == (
        "image: "
        f"test-region-docker.pkg.dev/test-project/walmart-demo/test-service@{digest}\n"
    )


def test_deploy_script_stops_before_rendering_for_an_invalid_digest(tmp_path):
    result, calls, rendered_service = _run_deploy_with_fake_commands(
        tmp_path, "not-a-digest"
    )

    assert result.returncode != 0
    assert "Could not resolve an immutable digest" in result.stderr
    assert "sops " not in calls
    assert "run services replace" not in calls
    assert not rendered_service.exists()
