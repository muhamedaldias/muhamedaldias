#!/usr/bin/env python3
"""Refresh the NOW line in config.json from the latest pushed public repository.

GitHub's REST API is reachable through `gh api` in environments where direct HTTPS is
blocked, or it can be read from a saved JSON array with --source-json (useful for tests
and reproducible refreshes). Nothing is written unless the candidate config validates.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

from signal_config import CONFIG_PATH, ConfigError, dump_config, load_config, validate

NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def repositories_from_gh(owner):
    """Fetch public repositories through the gh CLI (no secrets handled here)."""
    try:
        done = subprocess.run(
            ["gh", "api", "-X", "GET", f"users/{owner}/repos", "-f", "per_page=100", "-f", "sort=pushed"],
            capture_output=True, text=True, encoding="utf-8",
        )
    except FileNotFoundError:
        raise SystemExit("gh CLI not found; pass --source-json with a saved repository list")
    if done.returncode != 0:
        raise SystemExit(f"gh api failed: {done.stderr.strip()[:400]}")
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"gh api returned invalid JSON: {exc}")


def repositories_from_file(path):
    try:
        raw = Path(path).read_bytes()
    except FileNotFoundError:
        raise SystemExit(f"missing source file: {path}")
    # Accept UTF-8 with or without BOM, and UTF-16 with BOM (Windows PowerShell redirection).
    try:
        if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
            text = raw.decode("utf-16")
        else:
            text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"{path}: not UTF-8 or UTF-16 text: {exc}")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path}: invalid JSON: {exc}")
    if isinstance(data, dict) and isinstance(data.get("repos"), list):
        data = data["repos"]
    if not isinstance(data, list):
        raise SystemExit("source JSON must be an array of repository objects (or {\"repos\": [...]})")
    return data


def parse_pushed(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        moment = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def pick_latest(repos, exclude):
    """Pick the most recently pushed public, non-excluded repository (deterministic ties)."""
    excluded = {name.lower() for name in exclude}
    eligible = []
    for repo in repos:
        if not isinstance(repo, dict):
            continue
        name = repo.get("name")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name) or name.lower() in excluded:
            continue
        if repo.get("fork") or repo.get("archived") or repo.get("disabled") or repo.get("private"):
            continue
        pushed = parse_pushed(repo.get("pushed_at"))
        if pushed is None:
            continue
        eligible.append((pushed, name))
    if not eligible:
        return None
    eligible.sort(key=lambda item: (-item[0].timestamp(), item[1]))
    return eligible[0]


def parse_today(value):
    if value is None:
        return datetime.now(timezone.utc).date().isoformat()
    if not DATE_RE.fullmatch(value):
        raise SystemExit("--today must be YYYY-MM-DD")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise SystemExit(f"--today is not a real date: {value}")


def build_candidate(cfg, chosen, today):
    pushed, repo = chosen
    auto = cfg["now"]["auto"]
    copy = auto["targets"].get(repo)
    if copy is None:
        copy = {key: auto["fallback"][key].replace("{repo}", repo) for key in ("en", "ar")}
    candidate = json.loads(json.dumps(cfg))  # deep copy, keeps key order
    candidate["now"].update({"en": copy["en"], "ar": copy["ar"], "repo": repo, "updated": today})
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source-json", help="saved GitHub /users/{owner}/repos JSON array instead of calling gh api")
    parser.add_argument("--today", help="override the updated date as YYYY-MM-DD (default: UTC today)")
    parser.add_argument("--config", default=str(CONFIG_PATH), help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="print the selected repository without writing")
    args = parser.parse_args()

    config_path = Path(args.config)
    try:
        cfg = load_config(config_path)
    except ConfigError as exc:
        raise SystemExit(f"config error: {exc}")
    today = parse_today(args.today)
    auto = cfg["now"]["auto"]
    repos = repositories_from_file(args.source_json) if args.source_json else repositories_from_gh(auto["owner"])
    chosen = pick_latest(repos, auto.get("exclude", []))
    if chosen is None:
        raise SystemExit("no eligible public repository found")
    pushed, repo = chosen
    try:
        candidate = build_candidate(cfg, chosen, today)
        # Validate before comparing/writing so an over-long copy fails loudly.
        validate(candidate)
    except ConfigError as exc:
        raise SystemExit(f"refusing to write {config_path.name}: {exc}")
    changed = candidate["now"] != cfg["now"]
    if args.dry_run:
        print(f"now would be: {candidate['now']['repo']} (pushed {pushed.isoformat()}) · {candidate['now']['en']} · {candidate['now']['ar']}")
        return
    if not changed:
        print(f"now is up to date: {repo} (pushed {pushed.strftime('%Y-%m-%d')})")
        return
    dump_config(candidate, config_path)
    print(f"updated {config_path.name}: now → {repo} (pushed {pushed.strftime('%Y-%m-%d')}) · {candidate['now']['en']} · {candidate['now']['ar']}")


if __name__ == "__main__":
    try:
        main()
    except ConfigError as exc:
        sys.exit(f"config error: {exc}")
