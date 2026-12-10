/**
 * Runs for every request except /assets/* (see _routes.json).
 *
 * The one address the site should be known by. www and the Pages default
 * domain serve the same files, so they redirect here — otherwise Google
 * sees each as a duplicate of the real site. Preview deployments
 * (<hash>.personalbrand-2xw.pages.dev) are left alone; Pages marks them noindex.
 *
 * Every page, the home page included, is plain HTML built by
 * scripts/build_pages.py and carries its own tags, so nothing is injected here.
 */
const SITE = "https://besiserver.co.uk";
const ALIASES = new Set(["www.besiserver.co.uk", "personalbrand-2xw.pages.dev"]);

export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (ALIASES.has(url.hostname)) {
    return Response.redirect(SITE + url.pathname + url.search, 301);
  }
  return context.next();
}
