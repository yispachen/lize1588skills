from __future__ import annotations
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None

TRIGGER_RE = re.compile(r"use|when|whenever|must|trigger", re.I)
TRIGGER_TOKENS = [
    "\u89e6\u53d1",  # trigger
    "\u4f7f\u7528",  # use
    "\u7528\u4e8e",  # used for
    "\u5f53\u7528\u6237",  # when user
    "\u9002\u7528",  # applies to
    "\u9002\u5408",  # suitable for
]
ASCII_WORD_RE = re.compile(r"[a-z0-9][a-z0-9_.-]{1,}", re.I)
CJK_RUN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")
KEY_PHRASES = [
    "\u6280\u80fd",
    "\u4e71\u7801",
    "\u4e2d\u6587\u63cf\u8ff0",
    "\u4f7f\u7528\u4e0d\u5230",
    "\u4e0d\u53ef\u7528",
    "\u4e0d\u53ef\u89c1",
    "\u65e0\u6cd5\u89e6\u53d1",
    "\u89e6\u53d1\u5931\u8d25",
    "\u641c\u7d22",
    "\u89c4\u5212",
    "\u590d\u6742\u4efb\u52a1",
]


def _add_token(tokens: list[str], seen: set[str], token: str) -> None:
    token = token.strip("-_").lower()
    if len(token) >= 2 and token not in seen:
        seen.add(token)
        tokens.append(token)


def normalize_text(text: str) -> list[str]:
    if not text or not text.strip():
        return []
    lowered = text.lower()
    seen: set[str] = set()
    words: list[str] = []
    for phrase in KEY_PHRASES:
        if phrase in lowered:
            _add_token(words, seen, phrase)
    for match in ASCII_WORD_RE.finditer(lowered):
        _add_token(words, seen, match.group(0))
    for match in CJK_RUN_RE.finditer(lowered):
        run = match.group(0)
        if len(run) == 2:
            _add_token(words, seen, run)
        elif len(run) > 2:
            for size in (2, 3, 4):
                for i in range(0, len(run) - size + 1):
                    _add_token(words, seen, run[i : i + size])
    return words


def strip_optional_marker(text: str) -> str:
    text = text.lstrip("\ufeff")
    if text.startswith("<!--"):
        end = text.find("-->")
        if end != -1:
            rest = text[end + 3 :].lstrip("\r\n")
            if rest.startswith("---"):
                return rest
    return text


def extract_frontmatter(text: str) -> tuple[str | None, list[str]]:
    text = strip_optional_marker(text.replace("\r\n", "\n").replace("\r", "\n"))
    if not text.startswith("---\n"):
        return None, ["Missing frontmatter"]
    close = text.find("\n---\n", 4)
    if close == -1:
        return None, ["Missing frontmatter"]
    return text[4:close], []


def unquote_scalar(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        return str(value)
    v = value.strip()
    if len(v) >= 2 and ((v[0] == v[-1] == '"') or (v[0] == v[-1] == "'")):
        v = v[1:-1]
    return v


def simple_parse_frontmatter(frontmatter: str) -> dict[str, str]:
    result = {}
    lines = frontmatter.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw.startswith("|"):
            parts = []
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if nxt and not nxt[0].isspace():
                    break
                stripped = nxt.strip()
                if stripped:
                    parts.append(stripped)
                j += 1
            result[key] = " ".join(parts)
            i = j
            continue
        result[key] = unquote_scalar(raw)
        i += 1
    return result


def parse_skill_file(skill_file: Path) -> dict[str, object]:
    issues: list[str] = []
    try:
        text = skill_file.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return {"name": "", "description": "", "issues": ["Missing SKILL.md"]}
    frontmatter, fm_issues = extract_frontmatter(text)
    if fm_issues:
        return {"name": "", "description": "", "issues": fm_issues}
    data = None
    if yaml is not None:
        try:
            loaded = yaml.safe_load(frontmatter) or {}
            if isinstance(loaded, dict):
                data = loaded
            else:
                issues.append("Frontmatter is not a mapping")
        except Exception as exc:
            issues.append("YAML parse error: " + str(exc).splitlines()[0])
    if data is None:
        data = simple_parse_frontmatter(frontmatter or "")
    name = unquote_scalar(data.get("name"))
    description = unquote_scalar(data.get("description"))
    if not name:
        issues.append("Missing name")
    if not description:
        issues.append("Missing description")
    if len(description) < 80:
        issues.append("Weak description: under 80 characters")
    has_trigger = bool(TRIGGER_RE.search(description)) or any(token in description for token in TRIGGER_TOKENS)
    if description and not has_trigger:
        issues.append("Weak description: no clear trigger wording")
    if name and not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$", name):
        issues.append("Name contains unusual characters")
    return {"name": name, "description": description, "issues": issues}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills-root", default=str(Path.home() / ".codex" / "skills"))
    parser.add_argument("--skill-name", default="")
    parser.add_argument("--query", default="")
    args = parser.parse_args()

    root = Path(args.skills_root)
    if not root.is_dir():
        print(f"Skills root not found: {root}", file=sys.stderr)
        return 2

    dirs = sorted([p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")], key=lambda p: p.name.lower())
    rows = []
    for d in dirs:
        skill_file = d / "SKILL.md"
        if not skill_file.is_file():
            rows.append({
                "Directory": d.name,
                "Name": "",
                "DescriptionLength": 0,
                "Issues": "Missing SKILL.md",
                "QueryOverlap": "",
                "AliasCandidate": "",
            })
            continue
        parsed = parse_skill_file(skill_file)
        query_overlap = ""
        alias_candidate = ""
        if args.query.strip():
            query_words = normalize_text(args.query)
            haystack_words = set(normalize_text(" ".join([d.name, str(parsed["name"]), str(parsed["description"])])))
            hits = [word for word in query_words if word in haystack_words]
            if query_words:
                ratio = round(len(hits) / len(query_words), 2)
                query_overlap = f"{len(hits)}/{len(query_words)} ({ratio})"
                if ratio < 0.25 and len(hits) < 3 and parsed["name"]:
                    alias_candidate = "Query terms barely appear in description; consider a narrow alias or description edit."
        issues = parsed["issues"]
        rows.append({
            "Directory": d.name,
            "Name": parsed["name"],
            "DescriptionLength": len(str(parsed["description"])),
            "Issues": "; ".join(issues) if issues else "OK",
            "QueryOverlap": query_overlap,
            "AliasCandidate": alias_candidate,
        })

    by_name = defaultdict(list)
    for row in rows:
        if row["Name"]:
            by_name[row["Name"]].append(row)
    duplicates = {name: group for name, group in by_name.items() if len(group) > 1}
    for group in duplicates.values():
        for row in group:
            row["Issues"] = "Duplicate frontmatter name" if row["Issues"] == "OK" else row["Issues"] + "; Duplicate frontmatter name"

    if args.skill_name.strip():
        needle = args.skill_name.lower()
        target_rows = [row for row in rows if needle in row["Directory"].lower() or needle in str(row["Name"]).lower()]
    else:
        target_rows = rows

    total_skill_files = sum(1 for row in rows if row["Issues"] != "Missing SKILL.md")
    print("# Codex Skill Diagnostics")
    print()
    print("## Summary")
    print(f"SkillsRoot       : {root}")
    print(f"TotalDirectories : {len(dirs)}")
    print(f"TotalSkillFiles  : {total_skill_files}")
    print(f"Target           : {args.skill_name}")
    print(f"Query            : {args.query}")
    print(f"Matches          : {len(target_rows)}")
    print(f"DuplicateNames   : {len(duplicates)}")
    print()
    print("## Findings")
    if not target_rows:
        print(f"No matching skill directory or frontmatter name found for '{args.skill_name}'.")
    else:
        columns = ["Directory", "Name", "DescriptionLength", "Issues", "QueryOverlap", "AliasCandidate"]
        widths = {col: max(len(col), *(len(str(row[col])) for row in target_rows)) for col in columns}
        print(" ".join(col.ljust(widths[col]) for col in columns))
        print(" ".join("-" * widths[col] for col in columns))
        for row in sorted(target_rows, key=lambda r: r["Directory"].lower()):
            print(" ".join(str(row[col]).ljust(widths[col]) for col in columns))
    print()
    print("## Duplicate Names")
    if not duplicates:
        print("None found.")
    else:
        for name, group in sorted(duplicates.items()):
            print(f"- {name}: {', '.join(row['Directory'] for row in group)}")
    print()
    print("## Next Step Rules")
    print("- If SKILL.md or frontmatter is missing, fix metadata before testing trigger phrasing.")
    print("- If the skill exists but query overlap is low, edit only the description or add a narrow alias skill.")
    print("- If duplicate names exist, inspect both directories before editing either one.")
    print("- If all checks are OK, the issue may be a listing surface/runtime trigger expectation rather than a broken skill.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
