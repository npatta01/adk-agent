import os
import pwd
import subprocess
from pathlib import Path

from tljh import user
from tljh.user_creating_spawner import generate_system_username


WORKSHOP_REPO = "https://github.com/absurdwall/search-agent-study-group.git"
WORKSHOP_BRANCH = "main"
WORKSHOP_DIR = "search-agent-study-group"
GITPULLER = "/opt/tljh/user/bin/gitpuller"


def link_shared_workshop_env(spawner):
    # JupyterHub invokes pre_spawn_hook before UserCreatingSpawner.start().
    # Create the same deterministic account up front; UserCreatingSpawner's
    # later ensure_user call is idempotent.
    system_username = generate_system_username("jupyter-" + spawner.user.name)
    spawner.username_template = system_username
    user.ensure_user(system_username)
    account = pwd.getpwnam(system_username)
    workshop = Path(account.pw_dir) / WORKSHOP_DIR

    subprocess.run(
        [
            "runuser",
            "-u",
            account.pw_name,
            "--",
            GITPULLER,
            WORKSHOP_REPO,
            WORKSHOP_BRANCH,
            str(workshop),
        ],
        check=True,
    )
    os.chown(workshop, account.pw_uid, account.pw_gid)

    destination = workshop / ".env"
    if destination.exists() or destination.is_symlink():
        return

    destination.symlink_to("/srv/search-workshop/.env")
    os.lchown(destination, account.pw_uid, account.pw_gid)


c.Spawner.pre_spawn_hook = link_shared_workshop_env
