from urllib.parse import urlencode

COURSE_REPOSITORY = "/srv/search-workshop/course.git"
COURSE_NOTEBOOK = "lab/tree/adk-agent/presentations/pydata-global-2026/notebooks/00_setup.ipynb"

# The operator installs this read-only repository from reviewed course files.
c.Spawner.default_url = "/git-pull?" + urlencode(
    {
        "repo": f"file://{COURSE_REPOSITORY}",
        "branch": "main",
        "targetPath": "adk-agent",
        "urlpath": COURSE_NOTEBOOK,
    }
)
