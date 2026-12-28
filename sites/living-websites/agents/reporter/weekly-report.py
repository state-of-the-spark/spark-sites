"""Living Websites weekly owner report. Reads the plugin's REST data and writes an HTML preview.
It never sends anything. Usage: py -3 weekly-report.py <out.html>
Credentials come from the wordpress-sparkmysite MCP env (same source as other read-only checks)."""
import base64, datetime, html, json, os, sys, urllib.request

SITE = "https://sparkmysite.com"


def credentials():
    found = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "wordpress-sparkmysite" and isinstance(v, dict) and v.get("env"):
                    found.append(v["env"])
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for p in (os.path.expanduser("~/.claude.json"),
              os.path.expanduser("~/Documents/GitHub/grant-sparks/.mcp.json")):
        if os.path.exists(p):
            walk(json.load(open(p, encoding="utf-8")))
    env = found[0]
    user = next(v for k, v in env.items() if "USER" in k.upper())
    password = next(v for k, v in env.items() if "PASS" in k.upper())
    return base64.b64encode(f"{user}:{password}".encode()).decode()


def get(auth, endpoint):
    req = urllib.request.Request(f"{SITE}/wp-json/spark-living/v1/{endpoint}",
                                 headers={"Authorization": "Basic " + auth, "User-Agent": "living-report"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def e(value):
    return html.escape(str(value))


def render(state, results, today):
    since = (today - datetime.timedelta(days=7)).isoformat()
    ended = [r for r in results if r.get("ended", "") >= since]
    running = state.get("running")
    parts = ['<div style="font-family:Arial,sans-serif;color:#1d1d1f;max-width:560px;margin:24px auto;line-height:1.5">',
             f"<h2>Your website this week</h2><p>Week ending {today:%B %d, %Y}, {e(SITE)}</p>",
             "<h3>What we tested</h3>"]
    if not ended:
        parts.append("<p>No test finished this week.</p>")
    for r in ended:
        kept = "The new version is now on your site." if r.get("shipped") else "We kept your current version."
        parts.append(
            f"<p><b>{e(r['test_name'])}</b><br>Current: \"{e(r['a_label'])}\". New: \"{e(r['b_label'])}\".<br>"
            f"Visitors: {r['sessions_a']} saw the current one, {r['sessions_b']} saw the new one.<br>"
            f"Became a lead: {r['lead_rate_a']:.1%} current, {r['lead_rate_b']:.1%} new.<br>"
            f"{'' if r.get('met_minimum') else 'There were not enough visitors to call a winner. '}{kept}</p>")
    parts.append("<h3>What is running now</h3>")
    if running:
        parts.append(f"<p>{e(running.get('name', 'A test is running.'))}</p>")
    else:
        parts.append("<p>Nothing is running.</p>")
    ideas = state.get("suggestions") or []
    if ideas:
        parts.append("<h3>What we suggest next</h3><ul>")
        parts += [f"<li><b>{e(s['name'])}</b><br>{e(s.get('hypothesis', ''))}</li>" for s in ideas[:3]]
        parts.append("</ul>")
    parts.append("</div>")
    return '<!doctype html><meta charset="utf-8"><title>Weekly website report</title>' + "".join(parts)


if __name__ == "__main__":
    auth = credentials()
    page = render(get(auth, "state"), get(auth, "results"), datetime.date.today())
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote", sys.argv[1])
