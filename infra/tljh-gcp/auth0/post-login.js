function hubSlug(value) {
  return String(value || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

exports.onExecutePostLogin = async (event, api) => {
  const clientId = event.secrets.JUPYTERHUB_CLIENT_ID;
  if (!clientId || event.client?.client_id !== clientId) return;

  const namespace = String(event.secrets.CLAIM_NAMESPACE || "").replace(/\/+$/, "");
  if (!namespace.startsWith("https://")) {
    api.access.deny("JupyterHub login is not configured");
    return;
  }

  const strategy = event.connection?.strategy;
  let username;

  if (strategy === "google-oauth2") {
    const email = String(event.user?.email || "").toLowerCase();
    if (event.user?.email_verified !== true || !email.endsWith("@walmart.com")) {
      api.access.deny("Use a verified @walmart.com Google account");
      return;
    }
    username = `g-${hubSlug(email.split("@")[0])}`;
  } else if (strategy === "github") {
    username = `gh-${hubSlug(event.user?.nickname)}`;
  } else {
    api.access.deny("Use Google or GitHub to sign in");
    return;
  }

  if (!/^[a-z][a-z0-9-]{1,31}$/.test(username)) {
    api.access.deny("This identity cannot be used as a Hub username");
    return;
  }

  api.idToken.setCustomClaim(`${namespace}/hub_username`, username);
};
