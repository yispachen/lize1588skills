---
name: "codex-skill-diagnostics"
description: "诊断本地 Codex / Skills Manager 技能故障：技能乱码、中文描述没了、技能使用不到/无法触发、planning/anysearch 等技能不可见或不可用；检查 SKILL.md frontmatter、描述覆盖、多层 metadata、Skills Manager 同步、Codex++ Windows 路径/编码/沙盒/网络问题。"
---
# Codex Skill Diagnostics

Use this skill to diagnose local Codex skill visibility and triggering problems before editing or recreating a skill.

## Scope

Use this skill for:

- A skill directory exists but the skill is missing from `/列表`, `/list`, or the visible skills list.
- A skill is visible but not invoked for natural-language requests.
- The user asks whether a skill needs an alias skill, stronger description, or frontmatter fix.
- The user wants a minimal audit before changing an existing skill.

Do not use this skill to design a brand-new workflow skill. Use `skill-creator` for new skill creation or substantive skill rewrites.

## Workflow

1. State the diagnostic target and assumptions in one sentence.
2. Run `scripts/diagnose_codex_skills.ps1` with the target skill name and, when available, the failed user query.
3. Read the report and separate problems into four buckets:
   - installation or path problem
   - frontmatter or metadata problem
   - description coverage problem
   - expectation or trigger-model limitation
4. Recommend the smallest next action. Prefer a one-line description edit or narrow alias skill over rewriting the skill.
5. Do not edit the target skill unless the user explicitly asks for the fix.

## Skill List Chinese Description Diagnostics

Use this workflow when the user says "把技能改为中文", "技能描述改中文", asks why visible skill descriptions are still English, or wants the skill list easier to understand in Chinese without changing skill capabilities.

Treat this as a metadata diagnostics and localization task, not a skill rewrite.

1. State the scope first: which skill roots, plugin caches, and vendor caches are being audited; whether the user asked for report-only or actual edits.
2. Preserve capability files. Do not rewrite skill bodies, scripts, references, assets, runtime instructions, `name`, or trigger-critical English product/API keywords unless the user explicitly asks for a substantive skill rewrite.
3. Inspect every visible list metadata layer, not only `SKILL.md`. On this user's Windows setup, check both Codex and Skills Manager surfaces:
   - `SKILL.md` frontmatter `description`
   - `skills/**/agents/openai.yaml` `interface.short_description`, which the UI skill list may prefer for grey summary text
   - Skills Manager copies such as `$USERPROFILE/.skills-manager/skills/**/SKILL.md` and `$USERPROFILE/.skills-manager/skills-manager.db` `skills.description`
   - curated install/list cache such as `$CODEX_HOME/vendor_imports/skills-curated-cache.json`
   - relevant plugin caches under `$CODEX_HOME/plugins/cache/**/skills/**`
4. Prefer targeted scans such as `rg --files -g 'SKILL.md'` and specific `agents/openai.yaml` lookups over broad dependency walks.
5. Request write approval before editing locations outside the current workspace, especially `$CODEX_HOME/skills`, plugin caches, and vendor caches.
6. Avoid Chinese text corruption on Windows. Do not pipe Chinese text through PowerShell into Python or shell heredocs. Prefer UTF-8 file reads/writes through one runtime, or an ASCII-only script that decodes escaped text internally.
7. When rewriting YAML with .NET regex, do not use plain replacement strings if translated text contains `$` such as `$0.60`; use a match-evaluator callback or escape replacement text.
8. Generate short Chinese descriptions by Chinese punctuation boundaries such as `。`, not English periods. English periods inside `.docx`, `.xlsx`, `Next.js`, `Node.js`, or prices can split descriptions incorrectly.
9. Handle frontmatter that starts after a single HTML marker such as `<!-- section:model-capable -->`; do not silently skip those skills if they are in the active list.
10. Verify all edited layers after changes: parse frontmatter, compare `SKILL.md` descriptions against Skills Manager SQLite rows when present, confirm every visible skill still has `name` and `description`, confirm visible `short_description` text is Chinese-readable, check for consecutive question marks, U+FFFD replacement characters, or mojibake, and inspect bytes/codepoints rather than trusting terminal display alone.
11. Tell the user when plugin-cache or vendor-cache edits may be overwritten by plugin/curated updates, and when the app may need a restart or new thread before an already-open visible skill list refreshes.

Success standard: skill count unchanged, metadata parse succeeds, visible descriptions are Chinese-readable, no question-mark or replacement-character corruption remains, and capability files were not modified beyond visible metadata.

## Incident Playbook: Missing Skills After Metadata Edits

Use this playbook when several skills disappear from the visible list after description localization, Skills Manager sync, reverse sync, or manual `SKILL.md` edits. Treat this as a system consistency incident, not a single-skill repair.

### Failure Causes Seen On This Machine

- Corrupted frontmatter: Chinese `description` was written correctly once, then a second mojibake byte-fragment line was left inside the YAML block before the closing `---`. YAML loaders may skip the whole skill even though the directory and DB row still exist.
- Isolated sync: one layer was repaired while Skills Manager central copy, Codex target copy, Gemini/Trae target copies, and SQLite status were left inconsistent.
- False evidence from DB: `skills.status = ok`, `skill_targets.status = ok`, or a scenario binding only proves registration intent. It does not prove the target directory still exists or that `SKILL.md` parses.
- Encoding trap: Chinese text passed through PowerShell pipelines, heredocs, or regex replacements can become question marks, U+FFFD, C1 control characters, or mojibake. Terminal display can also show mojibake even when bytes are fine.
- Fragile diagnostic scripts: PowerShell regex, `$Matches`, empty optional arguments, and double-escaped regex patterns can create false `Missing frontmatter` reports. Prefer a UTF-8 Python/YAML parser for authoritative parse checks.
- Hash trap: Skills Manager `content_hash` / `source_hash` may not be a plain `SKILL.md` SHA256. Do not overwrite hashes with guessed algorithms.
- Stale session list: the visible skill list injected into an already-open Codex thread may not refresh after disk repair. Verify disk state, then tell the user to start a new thread or restart the app if needed.
- Noisy recursive scans: nested examples, vaults, candidate stores, and disappearing IDE temp folders can look broken but may not be active root skills. Separate active root skill dirs from nested archives.

### Required Execution Strategy

1. Freeze assumptions in one sentence: Skills Manager central copy is the intended source of truth unless the user says otherwise; target IDE folders are sync outputs.
2. Do a read-only audit before edits:
   - SQLite `skills`, `scenario_skills`, `scenario_skill_tools`, and `skill_targets`.
   - Central files under `$USERPROFILE/.skills-manager/skills/<skill>/SKILL.md`.
   - Target files under `$USERPROFILE/.codex/skills`, `$USERPROFILE/.gemini/config/skills`, `$USERPROFILE/.gemini/skills`, and `$USERPROFILE/.trae/skills` when registered.
   - Frontmatter parse for active root `*/SKILL.md`, tolerating one leading HTML marker before `---`.
3. Back up before writing:
   - Skills Manager DB if DB rows will be touched.
   - Every `SKILL.md` that will be changed.
4. Repair central metadata first:
   - Rebuild only the YAML frontmatter `name` and `description` from known-good DB or user-approved values.
   - Preserve body, scripts, references, hooks, assets, and runtime instructions.
   - Drop top-level non-key mojibake lines inside frontmatter.
5. Sync non-destructively from central to registered target folders:
   - Copy/overwrite files into targets.
   - Do not recursively delete target directories.
   - Create missing target folders when the DB says the target should exist.
6. Update DB status conservatively:
   - Mark repaired targets `ok` and clear `last_error` when verified.
   - Do not rewrite unknown hash fields unless the exact app hash algorithm is confirmed.
7. Verify before answering:
   - Active root skill parse bad count is `0`.
   - Target missing count is `0`.
   - The named skill exists in DB, active scenario, enabled tool switch, central path, and target path.
   - No repeated question-mark placeholder text, U+FFFD, C1 controls, or latin1-style mojibake remain in frontmatter.

### Prevention Rules

- Never do an isolated visible-list fix. Any skill visibility repair must check central copy, target copies, scenario bindings, and parse health together.
- Never trust terminal rendering for Chinese. Verify by UTF-8 direct read plus escaped/codepoint inspection or YAML parse.
- Avoid passing Chinese text through PowerShell into Python. If a script must write Chinese, use a UTF-8 runtime end to end, or keep source ASCII-only and decode `\uXXXX` internally.
- Prefer Python/YAML for frontmatter auditing and repair. Use PowerShell only for orchestration unless the operation is ASCII-only and simple.
- Keep diagnostic tooling itself ASCII-safe when it must run on Windows.
- Treat broad recursive scans as advisory. The authoritative visibility check is active root skill directories plus Skills Manager DB and registered targets.
- After repair, explicitly tell the user whether the current Codex thread may still have a stale injected skill list.

## Commands

From this skill directory:

```powershell
.\scripts\diagnose_codex_skills.ps1 -SkillName "volcengine-asr" -Query "why is my ASR skill missing from /list"
```

Audit all local skills:

```powershell
.\scripts\diagnose_codex_skills.ps1
```

Use a custom skill root:

```powershell
.\scripts\diagnose_codex_skills.ps1 -SkillsRoot "C:\Users\dell\.codex\skills"
```

## Report Interpretation

- `Missing SKILL.md`: the loader cannot use the directory as a skill.
- `Missing frontmatter`: add YAML frontmatter with `name` and `description`.
- `Weak description`: the skill may exist but fail natural-language routing.
- `Low query overlap`: the failed query uses terms absent from the description; add those terms or create a narrow alias skill.
- `Duplicate frontmatter name`: two skills compete for the same identity; inspect before editing.
- `Alias candidate`: a tiny alias skill may be better than bloating the main skill description.

## Guardrails

- This is read-only diagnostics by default.
- Do not delete, move, or bulk-edit skills.
- Do not expose secrets if a skill references `.env` or credential paths.
- Do not treat `/列表` absence as proof the skill is broken; the listing surface and runtime trigger surface may differ.
- Do not create speculative broad aliases. Add aliases only for repeated real user phrasing.
