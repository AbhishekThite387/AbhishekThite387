import json, os, urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "AbhishekThite387")
COLORS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionLevel}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req) as res:
        body = json.load(res)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def text(x, y, s, size=12, color="#e6edf3"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{s}</text>'

def cell(x, y, color):
    return f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{color}"/>'

def render(cal):
    weeks = cal["weeks"]
    width = 60 + len(weeks) * 15 + 15
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="195" '
           f'viewBox="0 0 {width} 195" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">',
           f'<rect width="{width}" height="195" rx="6" fill="#0d1117"/>',
           text(12, 24, f'{cal["totalContributions"]:,} contributions in the last year', 16),
           f'<rect x="8.5" y="38.5" width="{width-17}" height="148" rx="6" fill="none" stroke="#30363d"/>']
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(text(20, 74 + row * 15 + 10, name))
    last_month, last_x = None, -100
    for i, week in enumerate(weeks):
        x = 60 + i * 15
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last_month:
            if last_month is not None and x - last_x >= 30 and i < len(weeks) - 1:
                out.append(text(x, 62, first.strftime("%b")))
                last_x = x
            last_month = first.month
        for d in week["contributionDays"]:
            out.append(cell(x, 74 + d["weekday"] * 15, COLORS[d["contributionLevel"]]))
    lx = width - 150
    out.append(text(lx, 176, "Less", color="#8b949e"))
    for n, c in enumerate(COLORS.values()):
        out.append(cell(lx + 32 + n * 15, 166, c))
    out.append(text(lx + 110, 176, "More", color="#8b949e"))
    out.append("</svg>")
    return "".join(out)

if __name__ == "__main__":
    with open("contributions.svg", "w") as f:
        f.write(render(fetch()))
