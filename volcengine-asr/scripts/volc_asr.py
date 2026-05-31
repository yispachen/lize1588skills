#!/usr/bin/env python3
"""Local/web media to Volcengine/Doubao recorded-file ASR."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


SUBMIT_URL = "https://openspeech.bytedance.com/api/v3/auc/bigmodel/submit"
QUERY_URL = "https://openspeech.bytedance.com/api/v3/auc/bigmodel/query"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TOOLS_DIR = PROJECT_ROOT / ".tools" / "python"
DEFAULT_ENV_FILE = Path(os.environ.get("VOLCENGINE_ASR_ENV_FILE", Path.home() / ".codex" / "secrets" / "volcengine-asr.env"))
DIRECT_MEDIA_EXTS = {
    ".aac",
    ".flac",
    ".m4a",
    ".mkv",
    ".mov",
    ".mp3",
    ".mp4",
    ".ogg",
    ".opus",
    ".wav",
    ".webm",
    ".wma",
}


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if not value or value.startswith("填入"):
        raise SystemExit(f"Missing environment variable: {name}")
    return value


def tools_dir() -> Path:
    override = os.environ.get("VOLCENGINE_ASR_TOOLS_DIR")
    if override:
        return Path(override).expanduser()
    try:
        DEFAULT_TOOLS_DIR.mkdir(parents=True, exist_ok=True)
        probe = DEFAULT_TOOLS_DIR / ".write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return DEFAULT_TOOLS_DIR
    except OSError:
        return Path(tempfile.gettempdir()) / "volcengine-asr-tools" / "python"


def ensure_package(import_name: str, package_name: str) -> None:
    target_dir = tools_dir()
    if str(target_dir) not in sys.path:
        sys.path.insert(0, str(target_dir))
    if importlib.util.find_spec(import_name):
        return
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"installing dependency: {package_name} -> {target_dir}", file=sys.stderr)
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--target", str(target_dir), package_name]
    )
    importlib.invalidate_caches()
    if not importlib.util.find_spec(import_name):
        raise SystemExit(f"Dependency installed but still not importable: {import_name} in {target_dir}")


def request_json(
    url: str, headers: dict[str, str], body: dict[str, Any] | None = None
) -> tuple[dict[str, Any], dict[str, str]]:
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            payload = json.loads(text) if text else {}
            return payload, dict(resp.headers.items())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {detail}") from exc


def build_headers(task_id: str | None = None) -> dict[str, str]:
    headers = {
        "Content-Type": "application/json",
        "X-Api-App-Key": env("VOLCENGINE_ASR_APP_KEY"),
        "X-Api-Access-Key": env("VOLCENGINE_ASR_ACCESS_KEY"),
        "X-Api-Resource-Id": os.environ.get("VOLCENGINE_ASR_RESOURCE_ID", "volc.bigasr.auc"),
        "X-Api-Request-Id": task_id or str(uuid.uuid4()),
    }
    if task_id:
        headers["X-Api-Task-Id"] = task_id
    return headers


def is_url(value: str) -> bool:
    parsed = urllib.parse.urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_direct_media_url(value: str) -> bool:
    path = urllib.parse.urlparse(value).path.lower()
    return Path(path).suffix in DIRECT_MEDIA_EXTS


def infer_format(source: str, fallback: str = "mp3") -> str:
    path = urllib.parse.urlparse(source).path if is_url(source) else source
    suffix = Path(path).suffix.lower().lstrip(".")
    return suffix if suffix else fallback


def safe_stem(value: str) -> str:
    stem = Path(urllib.parse.urlparse(value).path).stem if is_url(value) else Path(value).stem
    stem = stem or hashlib.sha1(value.encode("utf-8")).hexdigest()[:12]
    return re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-")[:80] or "media"


def output_stem(value: str) -> str:
    stem = Path(urllib.parse.urlparse(value).path).stem if is_url(value) else Path(value).stem
    return (stem or safe_stem(value) or "media")[:80]


def default_output_dir(source: str) -> Path:
    return Path.cwd() / f"{output_stem(source)}ASR转译"


def build_context(hotwords: str, context: str) -> dict[str, Any] | None:
    context_data: dict[str, Any] = {}
    words = [word.strip() for word in hotwords.split(",") if word.strip()]
    if words:
        context_data["hotwords"] = [{"word": word} for word in words]
    if context.strip():
        context_data["context_type"] = "dialog_ctx"
        context_data["context_data"] = [{"text": context.strip()}]
    return context_data or None


def tos_client() -> Any:
    access_key = env("VOLCENGINE_TOS_ACCESS_KEY_ID")
    secret_key = env("VOLCENGINE_TOS_SECRET_ACCESS_KEY")
    endpoint = env("VOLCENGINE_TOS_ENDPOINT")
    region = env("VOLCENGINE_TOS_REGION")
    ensure_package("tos", "tos")
    import tos  # type: ignore

    return tos.TosClientV2(
        access_key,
        secret_key,
        endpoint,
        region,
    )


def presign_get_url(client: Any, bucket: str, key: str, expires: int) -> str:
    import tos  # type: ignore

    result = client.pre_signed_url(
        tos.HttpMethodType.Http_Method_Get,
        bucket=bucket,
        key=key,
        expires=expires,
    )
    for attr in ("signed_url", "url"):
        value = getattr(result, attr, None)
        if value:
            return str(value)
    if isinstance(result, str):
        return result
    raise SystemExit(f"Could not extract presigned URL from TOS response: {result!r}")


def upload_to_tos(file_path: Path, retention_days: int) -> dict[str, Any]:
    if not file_path.exists() or not file_path.is_file():
        raise SystemExit(f"Input file not found: {file_path}")
    bucket = env("VOLCENGINE_TOS_BUCKET")
    client = tos_client()
    digest = hashlib.sha1(str(file_path.resolve()).encode("utf-8")).hexdigest()[:10]
    date_part = datetime.now(timezone.utc).strftime("%Y/%m/%d")
    key = f"asr/{date_part}/{int(time.time())}-{digest}-{safe_stem(str(file_path))}{file_path.suffix.lower()}"
    client.put_object_from_file(bucket, key, str(file_path))
    expires = max(1, retention_days) * 24 * 3600
    url = presign_get_url(client, bucket, key, expires)
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires)
    return {
        "audio_url": url,
        "tos_bucket": bucket,
        "tos_object_key": key,
        "tos_retention_days": retention_days,
        "tos_presigned_expires_at_utc": expires_at.isoformat(),
    }


def download_web_audio(url: str, work_dir: Path) -> Path:
    ensure_package("yt_dlp", "yt-dlp")
    from yt_dlp import YoutubeDL  # type: ignore

    work_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(work_dir / "%(title).120B-%(id)s.%(ext)s")
    options = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": False,
        "restrictfilenames": True,
    }
    before = {p.resolve() for p in work_dir.glob("*") if p.is_file()}
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        downloaded = Path(ydl.prepare_filename(info)).resolve()
    if downloaded.exists():
        return downloaded
    after = [p for p in work_dir.glob("*") if p.is_file() and p.resolve() not in before]
    if after:
        return max(after, key=lambda p: p.stat().st_mtime)
    raise SystemExit("yt-dlp finished but no downloaded media file was found")


def resolve_input(args: argparse.Namespace) -> dict[str, Any]:
    source = args.input or args.audio_url
    if not source:
        raise SystemExit("Provide --input or --audio-url")
    retention_days = int(os.environ.get("VOLCENGINE_TOS_RETENTION_DAYS", "7"))
    metadata: dict[str, Any] = {
        "input": source,
        "input_type": "unknown",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    if args.audio_url or (is_url(source) and is_direct_media_url(source)):
        metadata.update({"input_type": "direct_media_url", "audio_url": source})
        return metadata

    if is_url(source):
        output_dir = Path(args.output_dir)
        downloaded = download_web_audio(source, output_dir / "_downloads")
        upload = upload_to_tos(downloaded, retention_days)
        metadata.update(
            {
                "input_type": "web_video_url",
                "downloaded_media_path": str(downloaded),
                "downloaded_media_format": infer_format(str(downloaded)),
                **upload,
            }
        )
        return metadata

    file_path = Path(source).expanduser().resolve()
    upload = upload_to_tos(file_path, retention_days)
    metadata.update(
        {
            "input_type": "local_file",
            "local_file_path": str(file_path),
            "local_file_format": infer_format(str(file_path)),
            **upload,
        }
    )
    return metadata


def submit(args: argparse.Namespace, audio_url: str) -> str:
    request: dict[str, Any] = {
        "model_name": "bigmodel",
        "enable_itn": True,
        "enable_punc": True,
        "enable_ddc": args.enable_ddc,
        "enable_speaker_info": True,
        "show_utterances": True,
        "enable_lid": True,
    }
    model_version = args.model_version or os.environ.get("VOLCENGINE_ASR_MODEL_VERSION", "400")
    if model_version:
        request["model_version"] = model_version
    context_data = build_context(args.hotwords, args.context)
    if context_data:
        request["corpus"] = {"context": json.dumps(context_data, ensure_ascii=False)}

    body = {
        "user": {"uid": os.environ.get("VOLCENGINE_ASR_UID", "codex-local")},
        "audio": {
            "format": args.format or infer_format(audio_url, "mp3"),
            "url": audio_url,
        },
        "request": request,
    }
    payload, headers = request_json(SUBMIT_URL, build_headers(), body)
    task_id = (
        headers.get("X-Api-Request-Id")
        or headers.get("x-api-request-id")
        or headers.get("X-Api-Task-Id")
        or headers.get("x-api-task-id")
        or payload.get("task_id")
        or payload.get("id")
    )
    if not task_id:
        raise SystemExit(f"Could not find task id in response:\n{json.dumps(payload, ensure_ascii=False, indent=2)}")
    return str(task_id)


def query(task_id: str) -> dict[str, Any]:
    payload, headers = request_json(QUERY_URL, build_headers(task_id), {})
    status = (
        headers.get("X-Api-Status-Code")
        or headers.get("x-api-status-code")
        or payload.get("status")
        or payload.get("code")
    )
    payload["_response_headers"] = headers
    payload["_status"] = status
    return payload


def has_transcript_payload(payload: dict[str, Any]) -> bool:
    result = payload.get("result")
    if not isinstance(result, dict):
        return False
    utterances = result.get("utterances")
    if isinstance(utterances, list) and len(utterances) > 0:
        return True
    return bool(str(result.get("text") or "").strip())


def is_done(payload: dict[str, Any]) -> bool:
    status = str(payload.get("_status", "")).lower()
    if status in {"20000000", "success", "succeeded", "done", "completed"}:
        return True
    if status in {"20000001", "processing", "running", "queued", "pending"}:
        return False
    if status:
        return False
    return has_transcript_payload(payload)


def is_failed(payload: dict[str, Any]) -> bool:
    status = str(payload.get("_status", "")).lower()
    return status.startswith("4") or status.startswith("5") or status in {"failed", "error"}


def ms_to_stamp(ms: int | float | None) -> str:
    total = max(0, int(ms or 0))
    millis = total % 1000
    seconds = total // 1000
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}.{millis:03d}"


def extract_segments(payload: dict[str, Any]) -> list[dict[str, Any]]:
    result = payload.get("result") or {}
    utterances = result.get("utterances") or []
    segments: list[dict[str, Any]] = []
    for index, item in enumerate(utterances, start=1):
        additions = item.get("additions") or {}
        speaker = (
            item.get("speaker")
            or item.get("speaker_id")
            or additions.get("speaker")
            or additions.get("speaker_id")
            or "Speaker 1"
        )
        if isinstance(speaker, int):
            speaker = f"Speaker {speaker}"
        elif str(speaker).isdigit():
            speaker = f"Speaker {int(speaker)}"
        segments.append(
            {
                "index": index,
                "speaker": str(speaker),
                "start_ms": item.get("start_time"),
                "end_ms": item.get("end_time"),
                "start": ms_to_stamp(item.get("start_time")),
                "end": ms_to_stamp(item.get("end_time")),
                "text": item.get("text", ""),
                "language": additions.get("lid_lang") or item.get("language"),
                "raw": item,
            }
        )
    if not segments and result.get("text"):
        segments.append(
            {
                "index": 1,
                "speaker": "Speaker 1",
                "start_ms": 0,
                "end_ms": None,
                "start": ms_to_stamp(0),
                "end": ms_to_stamp(0),
                "text": result["text"],
                "language": None,
                "raw": result,
            }
        )
    return segments


def raw_transcript_lines(title: str, source: str, segments: list[dict[str, Any]]) -> list[str]:
    lines = [
        f"# {title}",
        "",
        f"Source: {source}",
        "ASR: Volcengine/Doubao recorded-file ASR",
        "",
        "## Transcript",
        "",
    ]
    for seg in segments:
        lines.append(f"[{seg['start']} - {seg['end']}] {seg['speaker']}: {seg['text']}")
    return lines


def transcript_lines(title: str, source: str, segments: list[dict[str, Any]]) -> list[str]:
    speakers = sorted({str(seg.get("speaker", "Speaker 1")) for seg in segments})
    lines = [
        f"# {title}",
        "",
        f"Source: {source}",
        "ASR: Volcengine/Doubao recorded-file ASR",
        "Calibration: timestamp-preserving",
        "",
        "## Speaker Map",
        "",
    ]
    for speaker in speakers:
        lines.append(f"- {speaker}: unknown")
    lines.extend(["", "## Transcript", ""])
    for seg in segments:
        lines.append(f"[{seg['start']} - {seg['end']}] {seg['speaker']}: {seg['text']}")
    return lines


LIGHT_REPLACEMENTS = [
    (re.compile(r"\bwifi\b", re.IGNORECASE), "Wi-Fi"),
    (re.compile(r"\bcpu\b", re.IGNORECASE), "CPU"),
    (re.compile(r"\bddos\b", re.IGNORECASE), "DDoS"),
    (re.compile(r"\bip\b", re.IGNORECASE), "IP"),
    (re.compile(r"\bmac\b", re.IGNORECASE), "MAC"),
    (re.compile(r"\barp\b", re.IGNORECASE), "ARP"),
    (re.compile(r"\bnat\b", re.IGNORECASE), "NAT"),
]

MOJIBAKE_MARKERS = ("锟", "�", "鍏", "鐨", "鏄", "涓", "杩", "鎴", "妯", "€")


def mojibake_score(value: str) -> int:
    marker_penalty = sum(value.count(marker) for marker in MOJIBAKE_MARKERS) * 8
    replacement_penalty = value.count("?") * 2
    cjk_bonus = sum(1 for ch in value if "\u4e00" <= ch <= "\u9fff")
    ascii_bonus = sum(1 for ch in value if ch.isascii() and ch.isalnum()) // 3
    return cjk_bonus + ascii_bonus - marker_penalty - replacement_penalty


def repair_mojibake(value: str) -> tuple[str, str | None]:
    original_score = mojibake_score(value)
    best = value
    best_score = original_score
    best_codec: str | None = None
    for codec in ("gb18030", "gbk", "cp936"):
        try:
            candidate = value.encode(codec).decode("utf-8")
        except UnicodeError:
            continue
        score = mojibake_score(candidate)
        if score > best_score + 5:
            best = candidate
            best_score = score
            best_codec = codec
    return best, best_codec


def output_health_warnings(segments: list[dict[str, Any]], payload: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    status = str(payload.get("_status", ""))
    if not segments:
        result = payload.get("result") or {}
        if status == "20000000":
            warnings.append("ASR completed with no transcript segments. The media may be silent, unsupported, or contain no recognizable speech.")
        else:
            warnings.append(f"No transcript segments were produced; ASR status is {status or 'unknown'}.")
    joined = "\n".join(str(seg.get("text", "")) for seg in segments)
    if joined and any(marker in joined for marker in MOJIBAKE_MARKERS):
        warnings.append("Transcript text contains mojibake markers; calibrated output attempted encoding repair while raw_response.json remains unchanged.")
    return warnings

COMMAND_PATTERNS = [
    "display",
    "session",
    "source ip",
    "source-ip",
    "arp",
    "mac address",
    "nat session",
    "order by",
]


def apply_light_calibration(text: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    calibrated = text.strip()
    repaired, codec = repair_mojibake(calibrated)
    if codec:
        notes.append(f"repaired mojibake via {codec}->utf-8")
        calibrated = repaired
    for pattern, replacement in LIGHT_REPLACEMENTS:
        updated = pattern.sub(replacement, calibrated)
        if updated != calibrated:
            notes.append(f"normalized term: {replacement}")
            calibrated = updated
    calibrated = re.sub(r"\s+([,.;:!???????])", r"\1", calibrated)
    calibrated = re.sub(r"([\u4e00-\u9fff])\s+(Wi-Fi|CPU|IP|MAC|ARP|NAT|DDoS)\b", r"\1 \2", calibrated)
    calibrated = re.sub(r"\b(Wi-Fi|CPU|IP|MAC|ARP|NAT|DDoS)\s+([\u4e00-\u9fff])", r"\1 \2", calibrated)
    return calibrated, sorted(set(notes))


def segment_with_text(seg: dict[str, Any], text_value: str) -> dict[str, Any]:
    updated = dict(seg)
    updated["text"] = text_value
    return updated


def light_calibrate_segments(segments: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    calibrated: list[dict[str, Any]] = []
    changes: list[dict[str, Any]] = []
    for seg in segments:
        new_text, notes = apply_light_calibration(str(seg.get("text", "")))
        calibrated.append(segment_with_text(seg, new_text))
        if new_text != seg.get("text", ""):
            changes.append({
                "index": seg.get("index"),
                "start": seg.get("start"),
                "end": seg.get("end"),
                "speaker": seg.get("speaker"),
                "original": seg.get("text", ""),
                "calibrated": new_text,
                "confidence": "high",
                "basis": "deterministic light normalization",
                "notes": notes,
            })
    return calibrated, changes


def score_deep_calibration_need(segments: list[dict[str, Any]], metadata: dict[str, Any]) -> tuple[int, list[str], list[dict[str, Any]]]:
    joined = "\n".join(str(seg.get("text", "")) for seg in segments)
    lower = joined.lower()
    reasons: list[str] = []
    high_risk: list[dict[str, Any]] = []

    technical_hits = sum(1 for term in ["display", "nat", "arp", "mac", "session", "source ip", "ddos", "wi-fi", "wifi", "cpu"] if term in lower)
    if technical_hits >= 4:
        reasons.append("technical terms, commands, IP/MAC, or product-like terms are dense")

    suspicious_markers = ["? the", " top ", "top ?", "??", "??", "??"]
    if any(marker.lower() in lower for marker in suspicious_markers) and "display" in lower:
        reasons.append("ASR likely misrecognized CLI command fragments")

    if len(segments) > 80:
        reasons.append("utterance count is over 80")

    end_values = [seg.get("end_ms") for seg in segments if isinstance(seg.get("end_ms"), (int, float))]
    if end_values and max(end_values) >= 10 * 60 * 1000:
        reasons.append("media duration is over 10 minutes")

    if metadata.get("hotwords") or metadata.get("context"):
        reasons.append("user supplied hotwords or context")

    for seg in segments:
        text_value = str(seg.get("text", ""))
        text_lower = text_value.lower()
        if "display" in text_lower and ("? the" in text_lower or " top " in text_lower or "top ?" in text_lower):
            high_risk.append({
                "index": seg.get("index"),
                "start": seg.get("start"),
                "end": seg.get("end"),
                "speaker": seg.get("speaker"),
                "original": text_value,
                "suggested": "[unclear: " + text_value + "]",
                "confidence": "medium",
                "basis": "ASR context suggests a CLI command, but the exact command needs user context or AnySearch verification",
            })
        elif any(term in text_lower for term in COMMAND_PATTERNS) and "display" in text_lower:
            high_risk.append({
                "index": seg.get("index"),
                "start": seg.get("start"),
                "end": seg.get("end"),
                "speaker": seg.get("speaker"),
                "original": text_value,
                "suggested": text_value,
                "confidence": "low",
                "basis": "contains a technical command; preserve unless verified",
            })

    return len(reasons), reasons, high_risk


def deep_calibrate_segments(segments: list[dict[str, Any]], high_risk: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    by_index = {item.get("index"): item for item in high_risk}
    deep_segments: list[dict[str, Any]] = []
    changes: list[dict[str, Any]] = []
    for seg in segments:
        risk = by_index.get(seg.get("index"))
        if risk and risk.get("suggested", "").startswith("[unclear:"):
            deep_segments.append(segment_with_text(seg, str(risk["suggested"])))
            changes.append(risk)
        else:
            deep_segments.append(seg)
    return deep_segments, changes


def report_lines(
    source: str,
    level: int,
    reasons: list[str],
    light_changes: list[dict[str, Any]],
    deep_changes: list[dict[str, Any]],
    web_policy: str,
    health_warnings: list[str] | None = None,
) -> list[str]:
    lines = [
        "# Calibration Report",
        "",
        f"Source: {source}",
        f"Calibration level: {level}",
        "",
        "## Decision",
        "",
    ]
    if reasons:
        for reason in reasons:
            lines.append(f"- {reason}")
    else:
        lines.append("- No deep calibration trigger reached; light calibration only.")
    lines.extend(["", "## Web Verification", "", f"- {web_policy}", ""])

    lines.extend(["## Output Health", ""])
    if health_warnings:
        for warning in health_warnings:
            lines.append(f"- {warning}")
    else:
        lines.append("- No output health warnings.")
    lines.append("")

    lines.extend(["## Light Calibration Changes", ""])
    if light_changes:
        for item in light_changes:
            lines.append(f"- [{item['start']} - {item['end']}] {item['speaker']} confidence={item['confidence']}")
            lines.append(f"  - original: {item['original']}")
            lines.append(f"  - calibrated: {item['calibrated']}")
            lines.append(f"  - basis: {item['basis']}")
    else:
        lines.append("- No deterministic light changes.")

    lines.extend(["", "## Deep Calibration / Uncertain Items", ""])
    if deep_changes:
        for item in deep_changes:
            lines.append(f"- [{item['start']} - {item['end']}] {item['speaker']} confidence={item['confidence']}")
            lines.append(f"  - original: {item['original']}")
            lines.append(f"  - suggested: {item['suggested']}")
            lines.append(f"  - basis: {item['basis']}")
    else:
        lines.append("- No high-risk deep changes were applied.")
    return lines


def calibration_policy_from_args(args: argparse.Namespace) -> str:
    return getattr(args, "calibration", "auto") or "auto"


def write_outputs(output_dir: Path, payload: dict[str, Any], metadata: dict[str, Any], args: argparse.Namespace | None = None) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    segments = extract_segments(payload)
    health_warnings = output_health_warnings(segments, payload)
    source = metadata.get("input", metadata.get("audio_url", "unknown"))
    if args is not None:
        metadata["hotwords"] = getattr(args, "hotwords", "")
        metadata["context"] = getattr(args, "context", "")
        metadata["calibration_policy"] = calibration_policy_from_args(args)

    light_segments, light_changes = light_calibrate_segments(segments)
    score, reasons, high_risk = score_deep_calibration_need(light_segments, metadata)
    policy = metadata.get("calibration_policy", "auto")
    should_deep = policy == "deep" or (policy == "auto" and score >= 2)
    if policy == "raw":
        should_deep = False
        light_segments = segments
        light_changes = []
    deep_segments, deep_changes = deep_calibrate_segments(light_segments, high_risk) if should_deep else ([], [])

    web_policy = (
        "Public web verification was not executed by the CLI. When needed, the agent must use the anysearch skill first "
        "(search/batch_search/extract; list_domains before vertical queries), and only fall back to default search after reporting the reason."
    )

    (output_dir / "raw_response.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "segments.json").write_text(json.dumps(segments, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "job_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "raw_transcript.md").write_text(
        "\n".join(raw_transcript_lines("Raw Transcript", str(source), segments)) + "\n",
        encoding="utf-8",
    )

    calibrated = transcript_lines("Calibrated Transcript", str(source), light_segments)
    calibrated.extend(["", "## Calibration Notes", ""])
    if policy == "raw":
        calibrated.append("- Calibration policy was raw; transcript text matches ASR output.")
    elif light_changes:
        calibrated.append("- Applied deterministic light calibration for terminology, casing, spacing, and punctuation.")
    else:
        calibrated.append("- No deterministic light calibration changes were needed.")
    if should_deep:
        calibrated.append("- Deep calibration triggers were met; see deep_calibrated_transcript.md and calibration_report.md.")
    else:
        calibrated.append("- Deep calibration triggers were not met or were disabled.")
    (output_dir / "calibrated_transcript.md").write_text("\n".join(calibrated) + "\n", encoding="utf-8")

    if should_deep:
        deep_text = transcript_lines("Deep Calibrated Transcript", str(source), deep_segments)
        deep_text.extend(["", "## Calibration Notes", "", "- High-risk uncertain fragments are marked with [unclear: original ASR text].", "- Web verification must use anysearch first when public confirmation is needed."])
        (output_dir / "deep_calibrated_transcript.md").write_text("\n".join(deep_text) + "\n", encoding="utf-8")

    if health_warnings:
        calibrated.extend(["", "## Output Health", ""])
        calibrated.extend(f"- {warning}" for warning in health_warnings)
        (output_dir / "calibrated_transcript.md").write_text("\n".join(calibrated) + "\n", encoding="utf-8")

    report = report_lines(str(source), 2 if should_deep else (0 if policy == "raw" else 1), reasons, light_changes, deep_changes, web_policy, health_warnings)
    (output_dir / "calibration_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")


def poll_task(task_id: str, output_dir: Path, metadata: dict[str, Any], args: argparse.Namespace) -> None:
    deadline = time.time() + args.timeout
    last_payload: dict[str, Any] | None = None
    while time.time() < deadline:
        time.sleep(args.poll_interval)
        last_payload = query(task_id)
        if is_done(last_payload):
            metadata["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
            write_outputs(output_dir, last_payload, metadata, args)
            segments = extract_segments(last_payload)
            print(json.dumps({"status": "done", "task_id": task_id, "output_dir": str(output_dir), "segments": len(segments)}, ensure_ascii=False))
            return
        if is_failed(last_payload):
            print(json.dumps(last_payload, ensure_ascii=False, indent=2), file=sys.stderr)
            raise SystemExit(f"ASR task failed: {task_id}")
    if last_payload:
        print(json.dumps(last_payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit(f"Timed out waiting for task: {task_id}")


def transcribe(args: argparse.Namespace) -> None:
    load_env(Path(args.env_file))
    source = args.input or args.audio_url
    if not args.output_dir:
        args.output_dir = str(default_output_dir(source))
    metadata = resolve_input(args)
    audio_url = str(metadata["audio_url"])
    task_id = submit(args, audio_url)
    metadata["asr_task_id"] = task_id
    poll_task(task_id, Path(args.output_dir), metadata, args)


def reuse_task(args: argparse.Namespace) -> None:
    load_env(Path(args.env_file))
    source = args.source or args.task_id
    if not args.output_dir:
        args.output_dir = str(default_output_dir(source))
    metadata = {
        "input": source,
        "input_type": "reused_task",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "asr_task_id": args.task_id,
    }
    poll_task(args.task_id, Path(args.output_dir), metadata, args)


def main() -> None:
    parser = argparse.ArgumentParser(description="Local/web media to Volcengine recorded-file ASR")
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("transcribe", help="submit and poll an ASR job")
    t.add_argument("--input", default="", help="local media file, direct media URL, or webpage/video URL")
    t.add_argument("--audio-url", default="", help="direct public or presigned media URL; kept for compatibility")
    t.add_argument("--format", default="", help="audio/video format, e.g. mp3, wav, m4a, mp4")
    t.add_argument("--output-dir", default="", help="output directory; defaults to <cwd>/<input filename>ASR转译")
    t.add_argument("--env-file", default=str(DEFAULT_ENV_FILE))
    t.add_argument("--hotwords", default="", help="comma-separated glossary terms")
    t.add_argument("--context", default="", help="brief business/domain context for ASR")
    t.add_argument("--model-version", default="")
    t.add_argument("--enable-ddc", action="store_true", help="enable disfluency removal")
    t.add_argument("--calibration", choices=["auto", "raw", "light", "deep"], default="auto", help="calibration policy; auto writes light calibration and deep outputs when triggers are met")
    t.add_argument("--poll-interval", type=int, default=5)
    t.add_argument("--timeout", type=int, default=3600)
    t.set_defaults(func=transcribe)

    r = sub.add_parser("reuse-task", help="poll an already submitted ASR task without uploading media again")
    r.add_argument("--task-id", required=True, help="Volcengine request id/task id returned by submit")
    r.add_argument("--source", default="", help="optional original source path or URL for metadata/output naming")
    r.add_argument("--output-dir", default="", help="output directory; defaults to <source-or-task-id>ASR转译")
    r.add_argument("--env-file", default=str(DEFAULT_ENV_FILE))
    r.add_argument("--hotwords", default="", help="comma-separated glossary terms")
    r.add_argument("--context", default="", help="brief business/domain context for ASR")
    r.add_argument("--calibration", choices=["auto", "raw", "light", "deep"], default="auto")
    r.add_argument("--poll-interval", type=int, default=5)
    r.add_argument("--timeout", type=int, default=3600)
    r.set_defaults(func=reuse_task)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()



