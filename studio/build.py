"""Build the profile: python3 studio/build.py [--data snapshot.json] [--out folder]. Standard library only."""
import argparse
import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from dioramas import DIORAMAS
from hero import hero

USER = "romiluz13"


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    repos = " ".join(f'r{i}:repository(owner:"{USER}",name:"{name}"){{stargazerCount}}'
                     for i, name in enumerate(DIORAMAS))
    query = (f'{{user(login:"{USER}"){{contributionsCollection{{contributionCalendar{{totalContributions '
             f'weeks{{contributionDays{{contributionCount}}}}}}}}}} {repos}}}')
    request = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                     {"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise SystemExit(f"GitHub refused the query: {answer['errors']}")
    result = answer["data"]
    calendar = result.pop("user")["contributionsCollection"]["contributionCalendar"]
    return {"total": calendar["totalContributions"],
            "days": [d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]],
            "stars": {name: result[f"r{i}"]["stargazerCount"] for i, name in enumerate(DIORAMAS)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT)
    args = parser.parse_args()
    data = json.loads(args.data.read_text()) if args.data else fetch()
    if not any(data["days"]):
        raise SystemExit("No contributions in the data; keeping the current profile.")

    files = {}
    for theme in ("dark", "light"):
        files[f"art/hero-{theme}.svg"] = hero(data, theme)
        for name, draw in DIORAMAS.items():
            files[f"art/{name}-{theme}.svg"] = draw(theme)
    readme = (ROOT / "studio/README.template.md").read_text()
    for name, stars in data["stars"].items():
        readme = readme.replace(f"{{{{stars:{name}}}}}", str(stars))
    if "{{" in readme:
        raise SystemExit("A project has no star count; keeping the current profile.")
    files["README.md"] = readme

    (args.out / "art").mkdir(parents=True, exist_ok=True)
    for path, content in files.items():
        (args.out / path).write_text(content)


if __name__ == "__main__":
    main()
