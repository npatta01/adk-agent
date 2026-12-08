# Phoenix for the workshop

Open [the workshop Phoenix viewer](https://phoenix.np-training.dev) and use the
instructor-supplied shared viewer login. Attendees do not sign up. TLJH keeps its
own HTTPS login and private preparation access policy.

Phoenix runs on a separate VM; notebook kernels send traces over HTTPS. The
default OTLP HTTP endpoint is `https://phoenix.np-training.dev/v1/traces`.
For public and IP-restricted HTTPS, use the [workshop access runbook](../OPERATIONS.md).
`workshop.setup_workshop` uses the Hub username as the project name and
`run_agent` displays a link to that exact trace. Projects organize the class's
work; the shared viewer intentionally reads all projects and experiments.
Only synthetic prompts, orders, tool arguments/results and answers belong here.

## Credentials

| Browser account | Encrypted email field | Encrypted password field |
| --- | --- | --- |
| Shared viewer | `PHOENIX_VIEWER_EMAIL` | `PHOENIX_VIEWER_PASSWORD` |
| Local administrator | `PHOENIX_ADMIN_EMAIL` | `PHOENIX_ADMIN_PASSWORD` |

The private repository tracks [the SOPS-encrypted browser logins](operator-logins.enc.yaml).
The [repository SOPS policy](../../../.sops.yaml) uses Google Cloud KMS. Use
`secrets-sops` to retrieve the requested account for private delivery. Update
the encrypted record when a browser password changes. The attendee mirror
receives the reviewed teaching files only.

The deployment credentials, API keys, and JupyterHub owner record are kept in
the Git-ignored operator bundle at
`infra/tljh-gcp/adk-web-smoke/experiments/.env.phoenix.enc.yaml`.

Use separate credentials for the viewer and notebooks:

- The shared **VIEWER login** opens Phoenix in a browser and cannot write data.
- A dedicated **MEMBER API key** in `PHOENIX_API_KEY` exports traces and lets the
  Phoenix Client create datasets, experiments and evaluation results. It can
  read and change workshop data; it is not an ingestion-only secret. Never give
  notebooks an administrator/system credential or the viewer password.

The verification runner key expires **December 13, 2026 at 23:59 UTC**.
Replace it through the operator workflow before using it later.

## Configure the existing Hub

From the repository root, select the operator's existing SOPS-encrypted Phoenix
file containing `PHOENIX_API_KEY` and optionally `PHOENIX_BASE_URL`. Do not print
or paste its decrypted contents. First run the read-only check:

```bash
PHOENIX_SECRETS=/absolute/path/to/approved-phoenix.enc.yaml
sops exec-env "$PHOENIX_SECRETS" 'python3 infra/tljh-gcp/configure_phoenix.py --dry-run'
```

The helper authenticates the key against `/v1/user` over HTTPS, requires a MEMBER
identity, and inspects the shared env through IAP SSH. It refuses redirects when
authenticating, sends settings through SSH stdin, and prints only metadata.
The default target is project `np-public-training`, VM `tljh`, zone `us-east4-c`;
use `--project`, `--instance` and `--zone` for another deployment.

During the chosen rollout, apply the reviewed settings with the same file:

```bash
sops exec-env "$PHOENIX_SECRETS" 'python3 infra/tljh-gcp/configure_phoenix.py'
```

This replaces only the four Phoenix assignments in `/srv/search-workshop/.env`,
preserves other settings, makes a root-only backup, and atomically installs the
file as `root:jupyterhub-users` mode `0640`. The existing home and `/etc/skel/.env`
symlinks keep working. It changes no Python packages, users, firewall rules or
running kernels. `create.sh` includes the same non-secret defaults for a fresh
Hub, with a blank writer key that must be supplied before notebook setup.

For rollback, use the backup path printed by the successful update. From an IAP
SSH session, restore it without displaying its contents:

```bash
sudo install -o root -g jupyterhub-users -m 0640 /srv/search-workshop/.env.before-phoenix-BACKUP_ID /srv/search-workshop/.env
```

Choose the actual printed backup path. Keep that backup root-only and remove it
after accepting the rollout. Existing kernel environment variables take
precedence over `.env`; restart affected kernels when ready to load new settings.
The helper deliberately does not interrupt them.

## Install and sync before teaching

The shared user environment must match
[`notebooks/requirements.txt`](../../../notebooks/requirements.txt). It pins
Phoenix Client **3.8.0**, Phoenix Evals **3.10.0**, Phoenix OTEL **0.17.3** and the
ADK instrumentor **1.1.9**, alongside ADK **2.15.1**, LiteLLM **1.111.1** and
OpenAI **2.x**. These client/evals pins resolve with the workshop's Rich **15**.
Do not install the Phoenix server in the Hub environment: the verified server
is Phoenix **22.1.0** with OpenAI **3.x** in its own VM/venv. DeepEval **4.3.7**
requires Rich `<15`; keep that optional comparison in a separate environment.

Install the updated requirements during a maintenance window before restarting
learners' kernels. An existing Hub is not updated by merging this PR or by
nbgitpuller's file sync. From an IAP SSH session, with a reviewed copy of this
requirements file on the VM:

```bash
sudo /opt/tljh/user/bin/python -m pip install -r /path/to/reviewed/notebooks/requirements.txt
sudo /opt/tljh/user/bin/python -m pip check
```

The current startup config syncs the **public**
`absurdwall/search-agent-study-group` mirror. This repository is private. Review
and sync the intended teaching files to that mirror as a separate authorized
publication step; this PR does not publish private code or repoint nbgitpuller.
After that rollout, sync the mirror, start a fresh kernel and execute the setup
and one synthetic agent request. Confirm its exact trace opens in Phoenix.

The four active notebooks use the shared runtime and link the new viewer. The
two future product examples also use the endpoint defaults and an external
`.env`, without overwriting a learner's credentials. Their original Google model
requirements remain separate from the active OpenRouter course. Historical
saved results/screenshots retain their original provenance; endpoint changes do
not migrate old traces or mean the entire lesson was rerun.

## Experiments and evaluations

The installed Client/Evals packages support native Phoenix Experiments.
`client.experiments.run_experiment(dataset=..., task=..., evaluators=...)` runs the ADK task for every
dataset row and stores outputs and evaluations in the experiment. Instrumentation
links the task's ADK trace; instrumentation alone does not run an evaluation.
A dataframe evaluator grades records it is given and does not launch the agent.

Phoenix's built-in tool selection/invocation/response-handling judges provide
their own prompts and support multiple tools. An explicit expected answer or
case-specific rubric needs a separate evaluator that consumes it. A non-Gemini
judge can use OpenRouter through the OpenAI-compatible endpoint. This setup PR
adds the dependencies and destination, not a new evaluation lesson.

The separate deployment was tested with two ordinary TLJH users, five synthetic
order cases per user, ADK traces and 40 native evaluation results using
`openai/gpt-4.1-mini` as the non-Gemini agent/judge. Results are under the native
[five-case dataset's experiments](https://phoenix.np-training.dev/datasets/RGF0YXNldDox/experiments)
(viewer login required). That small check establishes neither classroom capacity
nor statistical judge accuracy.

Both the Hub and separate Phoenix VM were 4 GB at verification. The Phoenix VM
remains billable. Its 20 GB boot disk is deleted with the VM; it has no scheduled
backups. Arrange backups before treating workshop trace storage as durable.
The implementation checks and rollout limits are recorded in
[`VERIFICATION.md`](VERIFICATION.md).
