#!/usr/bin/env python3
"""Load and validate config.json — the single source for personal copy and facts."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from tech_icons import BRAND, USAGE
from signal_theme import arabic_indic, roman_numeral

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.json"
SECTION_IDS = ("about", "stack", "activity", "projects")
STAGES = ("CAPTURE", "DECODE", "PULSE", "TRANSMIT")
LAYER_IDS = ("languages", "frameworks", "tools", "cloud")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
PLATE_FILE_RE = re.compile(r"^plate-\d{2}-[a-z0-9-]+\.jpg$")


class ConfigError(ValueError):
    """Raised when config.json is missing, malformed or unsafe to render."""


def _text(mapping, key, where, *, max_len=160, allow_newline=False):
    if not isinstance(mapping, dict) or key not in mapping:
        raise ConfigError(f"{where}.{key} is required")
    value = mapping[key]
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{where}.{key} must be a non-empty string")
    if any(ord(ch) < 32 and ch != "\n" for ch in value):
        raise ConfigError(f"{where}.{key} contains a control character")
    if not allow_newline and ("\n" in value or "\r" in value):
        raise ConfigError(f"{where}.{key} must stay on one line")
    if value != value.strip():
        raise ConfigError(f"{where}.{key} has leading or trailing whitespace")
    if len(value) > max_len:
        raise ConfigError(f"{where}.{key} is {len(value)} chars; limit is {max_len}")
    return value


def _url(mapping, key, where):
    value = _text(mapping, key, where, max_len=240)
    if not value.startswith("https://") and not value.startswith("./"):
        raise ConfigError(f"{where}.{key} must start with https:// or ./")
    if any(ch.isspace() for ch in value):
        raise ConfigError(f"{where}.{key} must not contain whitespace")
    return value


def _section_map(cfg):
    sections = cfg.get("sections")
    if not isinstance(sections, list) or not sections:
        raise ConfigError("sections must be a non-empty list")
    seen = {}
    for i, sec in enumerate(sections):
        where = f"sections[{i}]"
        if not isinstance(sec, dict):
            raise ConfigError(f"{where} must be an object")
        sid = _text(sec, "id", where, max_len=16)
        if not re.fullmatch(r"[a-z]+", sid):
            raise ConfigError(f"{where}.id must be lowercase letters")
        if sid in seen:
            raise ConfigError(f"duplicate section id: {sid}")
        seen[sid] = sec
    if set(seen) != set(SECTION_IDS):
        raise ConfigError(f"sections must define exactly: {', '.join(SECTION_IDS)}")
    return seen


def stack_tools(cfg):
    """All stack tools in layer order as (layer_id, slug, usage) triples."""
    return [
        (layer["id"], item["slug"], item["usage"])
        for layer in cfg["stack"]["layers"]
        for item in layer["items"]
    ]


def validate(cfg):
    """Validate structure, lengths and URL safety; raise ConfigError on problems."""
    if not isinstance(cfg, dict):
        raise ConfigError("config root must be an object")
    if cfg.get("schema") != 1:
        raise ConfigError("schema must be 1")

    profile = cfg.get("profile")
    for key, limit in (
        ("name_en", 60), ("short_en", 40), ("name_ar", 40), ("handle", 39),
        ("repo", 80), ("raw_base", 120), ("brand", 40), ("ident", 30),
        ("build", 30), ("since", 30), ("kicker", 100), ("wordmark", 20), ("caption", 40),
    ):
        _text(profile, key, "profile", max_len=limit)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", profile["repo"]):
        raise ConfigError("profile.repo must look like owner/name")
    if not profile["raw_base"].startswith("https://raw.githubusercontent.com/"):
        raise ConfigError("profile.raw_base must be a raw.githubusercontent.com URL")

    for block, limits in (
        ("tagline", (("en", 60), ("ar", 56))),
        ("motto", (("en", 24), ("ar", 24))),
        ("story", (("en", 24), ("ar", 24))),
    ):
        for key, limit in limits:
            _text(cfg.get(block), key, block, max_len=limit)
    # Written to share two lines across the 900px hero, so bound the combined length too.
    if len(cfg["tagline"]["en"]) + len(cfg["motto"]["en"]) > 84:
        raise ConfigError("tagline.en + motto.en is too long to share the hero line (limit 84 chars)")
    if len(cfg["tagline"]["ar"]) + len(cfg["motto"]["ar"]) > 78:
        raise ConfigError("tagline.ar + motto.ar is too long to share the hero line (limit 78 chars)")

    personal = cfg.get("personal")
    for key, limit in (("en", 56), ("ar", 52)):
        _text(personal, key, "personal", max_len=limit)

    now = cfg.get("now")
    for key, limit in (("label_en", 12), ("label_ar", 12), ("en", 60), ("ar", 60), ("repo", 24)):
        _text(now, key, "now", max_len=limit)
    if not DATE_RE.fullmatch(_text(now, "updated", "now", max_len=10)):
        raise ConfigError("now.updated must be YYYY-MM-DD")
    auto = now.get("auto")
    _text(auto, "source", "now.auto", max_len=20)
    if auto["source"] != "github":
        raise ConfigError("now.auto.source must be github")
    _text(auto, "owner", "now.auto", max_len=39)
    exclude = auto.get("exclude")
    if not isinstance(exclude, list) or not all(isinstance(x, str) and x for x in exclude):
        raise ConfigError("now.auto.exclude must be a list of repository names")
    targets = auto.get("targets")
    if not isinstance(targets, dict):
        raise ConfigError("now.auto.targets must be an object")
    for repo, copy in targets.items():
        if not isinstance(repo, str) or not repo:
            raise ConfigError("now.auto.targets keys must be repository names")
        _text(copy, "en", f"now.auto.targets.{repo}", max_len=60)
        _text(copy, "ar", f"now.auto.targets.{repo}", max_len=60)
    fallback = auto.get("fallback")
    for key, limit in (("en", 44), ("ar", 44)):
        value = _text(fallback, key, "now.auto.fallback", max_len=limit)
        if "{repo}" not in value:
            raise ConfigError(f"now.auto.fallback.{key} must contain {{repo}}")

    about = cfg.get("about")
    log = about.get("log") if isinstance(about, dict) else None
    if not isinstance(log, list) or not 1 <= len(log) <= 8:
        raise ConfigError("about.log must contain 1 to 8 entries")
    for i, entry in enumerate(log):
        where = f"about.log[{i}]"
        _text(entry, "tag", where, max_len=28)
        _text(entry, "en", where, max_len=62)
        compact = entry.get("compact")
        if not isinstance(compact, list) or not 1 <= len(compact) <= 2:
            raise ConfigError(f"{where}.compact must contain one or two lines")
        for j, line in enumerate(compact):
            if not isinstance(line, str) or not line.strip() or len(line) > 42 or "\n" in line:
                raise ConfigError(f"{where}.compact[{j}] must be a single line up to 42 chars")

    sections = _section_map(cfg)
    for sid, sec in sections.items():
        where = f"sections[{sid}]"
        chapter = SECTION_IDS.index(sid) + 1
        no = _text(sec, "no", where, max_len=2)
        if not re.fullmatch(r"\d{2}", no):
            raise ConfigError(f"{where}.no must be two digits")
        if no != f"{chapter:02d}":
            raise ConfigError(f"{where}.no must be {chapter:02d} for {sid}")
        if _text(sec, "no_ar", where, max_len=2) != arabic_indic(no):
            raise ConfigError(f"{where}.no_ar must match {sid} as Arabic-Indic digits")
        if _text(sec, "roman", where, max_len=4) != roman_numeral(chapter):
            raise ConfigError(f"{where}.roman must be {roman_numeral(chapter)} for {sid}")
        stage = _text(sec, "stage_en", where, max_len=12)
        if stage != STAGES[chapter - 1]:
            raise ConfigError(f"{where}.stage_en must be {STAGES[chapter - 1]} for {sid}")
        _text(sec, "stage_ar", where, max_len=12)
        _text(sec, "ar", where, max_len=18)
        _text(sec, "en", where, max_len=16)
        _text(sec, "command", where, max_len=36)
        _text(sec, "meta", where, max_len=24)
        _text(sec, "beat_en", where, max_len=110)
        _text(sec, "beat_ar", where, max_len=110)

    stack = cfg.get("stack")
    layers = stack.get("layers") if isinstance(stack, dict) else None
    if not isinstance(layers, list) or len(layers) != len(LAYER_IDS):
        raise ConfigError(f"stack.layers must contain exactly {len(LAYER_IDS)} layers: {', '.join(LAYER_IDS)}")
    seen_slugs = set()
    layer_ids = []
    for i, layer in enumerate(layers):
        where = f"stack.layers[{i}]"
        if not isinstance(layer, dict):
            raise ConfigError(f"{where} must be an object")
        layer_id = _text(layer, "id", where, max_len=16)
        if layer_id not in LAYER_IDS:
            raise ConfigError(f"{where}.id must be one of: {', '.join(LAYER_IDS)}")
        layer_ids.append(layer_id)
        items = layer.get("items")
        if not isinstance(items, list) or not 1 <= len(items) <= 6:
            raise ConfigError(f"{where}.items must contain 1 to 6 tools")
        for j, item in enumerate(items):
            iw = f"{where}.items[{j}]"
            if not isinstance(item, dict):
                raise ConfigError(f"{iw} must be an object")
            slug = _text(item, "slug", iw, max_len=24)
            if slug not in BRAND:
                raise ConfigError(f"{iw}.slug is not a known Simple Icons brand: {slug}")
            if slug in seen_slugs:
                raise ConfigError(f"duplicate stack slug: {slug}")
            seen_slugs.add(slug)
            usage = _text(item, "usage", iw, max_len=12)
            if usage not in USAGE:
                raise ConfigError(f"{iw}.usage must be one of: {', '.join(USAGE)}")
    if tuple(layer_ids) != LAYER_IDS:
        raise ConfigError(f"stack.layers must be ordered: {', '.join(LAYER_IDS)}")

    activity = cfg.get("activity")
    milestones = activity.get("milestones") if isinstance(activity, dict) else None
    if not isinstance(milestones, list) or not 1 <= len(milestones) <= 10:
        raise ConfigError("activity.milestones must contain 1 to 10 entries")
    seen_no, seen_dates = set(), set()
    for i, milestone in enumerate(milestones):
        where = f"activity.milestones[{i}]"
        if not isinstance(milestone, dict):
            raise ConfigError(f"{where} must be an object")
        no = _text(milestone, "no", where, max_len=2)
        if not re.fullmatch(r"\d{2}", no):
            raise ConfigError(f"{where}.no must be two digits")
        if no in seen_no:
            raise ConfigError(f"duplicate milestone number: {no}")
        seen_no.add(no)
        when = _text(milestone, "date", where, max_len=10)
        if not DATE_RE.fullmatch(when):
            raise ConfigError(f"{where}.date must be YYYY-MM-DD")
        try:
            date.fromisoformat(when)
        except ValueError as exc:
            raise ConfigError(f"{where}.date is not a calendar date") from exc
        if when in seen_dates:
            raise ConfigError(f"duplicate milestone date: {when}")
        seen_dates.add(when)
        _text(milestone, "label", where, max_len=20)

    projects = cfg.get("projects")
    if not isinstance(projects, list) or not 1 <= len(projects) <= 6:
        raise ConfigError("projects must contain 1 to 6 entries")
    for i, project in enumerate(projects):
        where = f"projects[{i}]"
        if not re.fullmatch(r"\d{2}", _text(project, "no", where, max_len=2)):
            raise ConfigError(f"{where}.no must be two digits")
        _text(project, "tag_en", where, max_len=28)
        _text(project, "name", where, max_len=48)
        _text(project, "desc_en", where, max_len=140)
        _url(project, "url", where)
        if not project["url"].startswith("https://github.com/"):
            raise ConfigError(f"{where}.url must be a github.com URL")

    plates = cfg.get("plates")
    if not isinstance(plates, list) or not 1 <= len(plates) <= 6:
        raise ConfigError("plates must contain 1 to 6 entries")
    seen_files, seen_plate_no = set(), set()
    for i, plate in enumerate(plates):
        where = f"plates[{i}]"
        if not isinstance(plate, dict):
            raise ConfigError(f"{where} must be an object")
        no = _text(plate, "no", where, max_len=2)
        if not re.fullmatch(r"\d{2}", no):
            raise ConfigError(f"{where}.no must be two digits")
        if no in seen_plate_no:
            raise ConfigError(f"duplicate plate number: {no}")
        seen_plate_no.add(no)
        file = _text(plate, "file", where, max_len=64)
        if not PLATE_FILE_RE.fullmatch(file):
            raise ConfigError(f"{where}.file must look like plate-01-name.jpg")
        if not file.startswith(f"plate-{no}-"):
            raise ConfigError(f"{where}.file must start with plate-{no}-")
        if file in seen_files:
            raise ConfigError(f"duplicate plate file: {file}")
        seen_files.add(file)
        _text(plate, "tag", where, max_len=28)
        _text(plate, "caption", where, max_len=140)
        _text(plate, "alt", where, max_len=170)
        for key in ("tag", "caption", "alt"):
            bad = [ch for ch in ("|", "<", ">") if ch in plate[key]]
            if key == "alt":
                bad += [ch for ch in ("[", "]") if ch in plate["alt"]]
            if bad:
                raise ConfigError(f"{where}.{key} must not contain markdown/table characters: {' '.join(bad)}")
        _url(plate, "url", where)
        if not plate["url"].startswith("https://github.com/"):
            raise ConfigError(f"{where}.url must be a github.com URL")

    footer = cfg.get("footer")
    for key, limit in (
        ("command", 48), ("end_label", 36), ("status", 36), ("signature_en", 40),
        ("seal_ar", 12), ("seal_sub", 16), ("closing_ar", 46), ("closing_en", 56), ("ink_note", 30),
    ):
        _text(footer, key, "footer", max_len=limit)

    for block in ("social", "links"):
        items = cfg.get(block)
        if not isinstance(items, list) or not items:
            raise ConfigError(f"{block} must be a non-empty list")
        for i, item in enumerate(items):
            where = f"{block}[{i}]"
            _text(item, "label", where, max_len=40)
            if block == "social":
                _url(item, "url", where)
            else:
                _url(item, "href", where)
    return cfg


def load_config(path=CONFIG_PATH):
    path = Path(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ConfigError(f"missing {path}") from exc
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{path.name}: invalid JSON: {exc}") from exc
    return validate(cfg)


def dump_config(cfg, path=CONFIG_PATH):
    validate(cfg)
    text = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    Path(path).write_bytes(text.replace("\r\n", "\n").encode("utf-8"))


def section(cfg, section_id):
    for sec in cfg["sections"]:
        if sec["id"] == section_id:
            return sec
    raise KeyError(section_id)


if __name__ == "__main__":
    loaded = load_config()
    tools = stack_tools(loaded)
    print(
        f"config OK: {loaded['profile']['handle']} · {len(loaded['projects'])} projects · "
        f"{len(loaded['about']['log'])} about nodes · {len(loaded['activity']['milestones'])} milestones · "
        f"{len(tools)} tools in {len(loaded['stack']['layers'])} layers · {len(loaded['plates'])} plates"
    )
