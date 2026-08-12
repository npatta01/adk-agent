import os
from pathlib import Path
import subprocess


CREATE = Path(__file__).parents[1] / "infra" / "tljh-gcp" / "create.sh"
REQUIREMENTS = Path(__file__).parents[1] / "notebooks" / "requirements.txt"


def test_create_configures_skeleton_and_canonical_requirements(tmp_path):
    captured_startup = tmp_path / "startup.sh"
    fake_gcloud = tmp_path / "gcloud"
    fake_gcloud.write_text(
        """#!/usr/bin/env bash
case "$*" in
  *"compute networks describe"*) exit 0 ;;
  *"compute addresses describe"*"--format=value(address)"*) echo 192.0.2.1; exit 0 ;;
  *"compute addresses describe"*) exit 1 ;;
  *"compute firewall-rules describe"*) exit 1 ;;
  *"compute instances describe"*) exit 1 ;;
  *"compute instances create"*)
    for argument in "$@"; do
      case "$argument" in
        startup-script=*) cp "${argument#startup-script=}" "$CAPTURED_STARTUP" ;;
      esac
    done
    ;;
esac
"""
    )
    fake_gcloud.chmod(0o755)
    environment = os.environ | {
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "CAPTURED_STARTUP": str(captured_startup),
        "GCP_PROJECT": "test-project",
        "ADMIN_USER": "gh-test",
    }

    subprocess.run([str(CREATE)], env=environment, check=True, capture_output=True)

    startup = captured_startup.read_text()
    skeleton_link = startup.index(
        "ln -sfn /srv/search-workshop/.env /etc/skel/.env"
    )
    bootstrap_admin = startup.index("python3 /tmp/tljh-bootstrap.py --admin")
    assert skeleton_link < bootstrap_admin

    embedded_requirements = startup.split(
        "cat >/tmp/workshop-requirements.txt <<'REQUIREMENTS'\n",
        maxsplit=1,
    )[1].split("\nREQUIREMENTS\n", maxsplit=1)[0]
    assert embedded_requirements == REQUIREMENTS.read_text(encoding="utf-8").strip()
    assert (
        "/opt/tljh/user/bin/python -m pip install "
        "-r /tmp/workshop-requirements.txt nbgitpuller"
    ) in startup
