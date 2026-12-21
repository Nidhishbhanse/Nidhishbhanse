#!/usr/bin/env python3
"""Render the profile SVG from the original avatar and verified GitHub public metrics."""
import argparse
import base64
import datetime as dt
import html
import json
import os
import pathlib
import urllib.request
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[1]
USERNAME = "Nidhishbhanse"
API = "https://api.github.com"

def api_get(endpoint):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "nidhish-profile-readme",
               "X-GitHub-Api-Version": "2022-11-28"}
    # All fetched metrics are public; no account secrets or personal token required.
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(API + endpoint, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        # Repository-scoped workflow token may not have access to an endpoint.
        # Only retry as a public, unauthenticated request.
        if token and exc.code in (401, 403, 404):
            headers.pop("Authorization", None)
            with urllib.request.urlopen(urllib.request.Request(API + endpoint, headers=headers), timeout=30) as response:
                return json.load(response)
        raise

def collect_public_stats():
    user = api_get(f"/users/{USERNAME}")
    stars, page = 0, 1
    while True:
        batch = api_get(f"/users/{USERNAME}/repos?type=owner&per_page=100&page={page}")
        if not isinstance(batch, list):
            raise ValueError("GitHub returned an unexpected repository response.")
        stars += sum(int(repo["stargazers_count"]) for repo in batch if not repo.get("private", False))
        if len(batch) < 100:
            break
        page += 1
    return {"public_repos": int(user["public_repos"]), "followers": int(user["followers"]),
            "stars": stars, "updated": dt.datetime.now(dt.timezone.utc).date().isoformat(),
            "source": "GitHub REST API (public profile)"}

def validate(stats):
    for key in ("public_repos", "followers", "stars"):
        value = stats[key]
        if type(value) is not int or value < 0:
            raise ValueError(f"Invalid metric: {key}")
    dt.date.fromisoformat(stats["updated"])

def draw(stats):
    validate(stats)
    avatar = base64.b64encode((ROOT / "assets/ASCII_Avatar.png").read_bytes()).decode("ascii")
    fg, label, dim, line, bg = "#e6edf3", "#8BD8A6", "#8d9a9d", "#303d3c", "#121416"
    mono = "DejaVu Sans Mono, Liberation Mono, monospace"
    def txt(x,y,value,size=20,color=fg,bold=False,anchor="start"):
        return f'<text x="{x}" y="{y}" font-family="{mono}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{html.escape(str(value))}</text>'
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="560" viewBox="0 0 1200 560" role="img" aria-labelledby="title desc">',
        '<title id="title">Nidhish Bhanse | Developer identity</title>',
        '<desc id="desc">Terminal-style identity card with the original ASCII portrait, academic and research profile, and public GitHub statistics.</desc>',
        f'<rect width="1200" height="560" rx="12" fill="{bg}"/>',
        f'<rect x="1" y="1" width="1198" height="558" rx="11" fill="none" stroke="{line}" stroke-width="2"/>',
        '<rect x="1" y="1" width="1198" height="46" rx="11" fill="#1a2021"/>',
        f'<path d="M1 47H1199" stroke="{line}"/>',
        '<circle cx="24" cy="24" r="5" fill="#ef786d"/><circle cx="42" cy="24" r="5" fill="#deb367"/><circle cx="60" cy="24" r="5" fill="#70c59b"/>',
        txt(83,30,"nidhish@github:~$ whoami --verbose",18,fg,True),
        txt(1178,30,"README.md",15,dim,False,"end"),
        f'<path d="M486 66V537" stroke="{line}"/>',
        txt(26,79,"PORTRAIT / ASCII",15,label,True),
        txt(462,79,"1960 × 1960 px",13,dim,False,"end"),
        # PNG is a lossless format conversion of the original WebP pixels.
        f'<image x="22" y="89" width="448" height="448" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{avatar}"/>',
        txt(508,79,"SYSTEM.INFO",15,label,True),
        txt(508,121,"NIDHISH BHANSE",35,fg,True),
        txt(508,149,"@Nidhishbhanse",18,dim),
        f'<path d="M508 166H1174" stroke="{line}"/>',
    ]
    info = [
        ("Role", "Computer Science Undergraduate"),
        ("Host", "Dakota State University"),
        ("Minor", "Artificial Intelligence / Machine Learning"),
        ("Research", "Post-Quantum Cryptography"),
        ("Location", "Madison, South Dakota"),
        ("Tools", "Python · C# · Git · Linux"),
        ("Focus", "Software Development · Secure Computing")
    ]
    for i,(key,value) in enumerate(info):
        y=193+i*30
        parts += [txt(508,y,key,18,label,True),txt(642,y,":",16,dim),txt(675,y,value,18,fg)]
    parts.extend([
        f'<path d="M508 386H1174" stroke="{line}"/>',
        txt(508,411,"GITHUB.STATS",15,label,True),
        txt(1174,411,"Refresh: "+stats["updated"],13,dim,False,"end"),
    ])
    for i,(metric_name,metric) in enumerate((("PUBLIC REPOS",stats["public_repos"]),("FOLLOWERS",stats["followers"]),("REPO STARS",stats["stars"]))):
        x=508+i*225
        parts += [f'<rect x="{x}" y="424" width="216" height="76" rx="4" fill="#18201f" stroke="{line}"/>',
                  txt(x+13,446,metric_name,13,dim,True),txt(x+13,483,f"{metric:,}",30,fg,True)]
    parts += [
        f'<path d="M508 516H1174" stroke="{line}"/>',
        txt(508,540,"github.com/Nidhishbhanse",16,label),
        txt(1174,540,"PUBLIC METRICS",13,dim,False,"end"),
        "</svg>"
    ]
    return "\n".join(parts)+"\n"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="Use the saved, dated snapshot without querying GitHub.")
    args=ap.parse_args()
    stats_path=ROOT / "data/stats.json"
    if args.offline:
        stats=json.loads(stats_path.read_text())
    else:
        stats=collect_public_stats()
    svg=draw(stats)
    # Validate all values and render before replacing existing artifacts.
    (ROOT / "assets/profile.svg").write_text(svg, encoding="utf-8")
    if not args.offline:
        stats_path.write_text(json.dumps(stats, indent=2)+"\n", encoding="utf-8")
    print(f"Rendered from {stats['source']} ({stats['updated']}).")

if __name__ == "__main__":
    main()
