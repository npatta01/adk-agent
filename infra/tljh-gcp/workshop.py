from urllib.parse import urlencode

c.Spawner.default_url = "/git-pull?" + urlencode(
    {
        "repo": "https://github.com/absurdwall/search-agent-study-group.git",
        "branch": "main",
        "targetPath": "search-agent-study-group",
        "urlpath": "lab/tree/search-agent-study-group",
    }
)
