from urllib.parse import urlencode

from dotenv import dotenv_values


c.Spawner.environment = {
    key: value
    for key, value in dotenv_values("/srv/search-workshop/.env").items()
    if value is not None
}
c.Spawner.default_url = "/git-pull?" + urlencode(
    {
        "repo": "https://github.com/absurdwall/search-agent-study-group.git",
        "branch": "main",
        "targetPath": "search-agent-study-group",
        "urlpath": "lab/tree/search-agent-study-group",
    }
)
