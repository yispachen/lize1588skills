#!/usr/bin/env python3
"""Dual-engine ASR orchestrator.

This script keeps Volcengine as the stable fallback while adding a TurboScribe
browser-driver path. Transcription requests are upload-approved by default;
account changes are human handoffs, not an automatic free-quota scheduler.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BJT = ZoneInfo("Asia/Shanghai")
MAX_TURBOSCRIBE_SECONDS = 30 * 60
DEFAULT_CHUNK_SECONDS = 28 * 60
DEFAULT_OVERLAP_SECONDS = 5


def bjt_now() -> str:
    return datetime.now(BJT).isoformat(timespec="seconds")


def output_stem(value: str) -> str:
    name = Path(value).stem if value else "asr"
    return "".join(ch for ch in name if ch not in '<>:"/\\|?*').strip() or "asr"


def default_output_dir(source: str) -> Path:
    return Path.cwd() / f"{output_stem(source)}ASR转译"


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, encoding="utf-8", errors="replace", capture_output=True)


def probe_duration_seconds(source: str) -> float | None:
    if source.startswith(("http://", "https://")):
        return None
    if not shutil.which("ffprobe"):
        return None
    result = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            source,
        ]
    )
    if result.returncode != 0:
        return None
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None


def make_chunks(source: str, output_dir: Path, duration: float | None, args: argparse.Namespace) -> list[dict]:
    if source.startswith(("http://", "https://")) or duration is None or duration <= MAX_TURBOSCRIBE_SECONDS:
        return [{"index": 0, "source": source, "offset_seconds": 0.0, "duration_seconds": duration}]
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required to split media over 30 minutes.")

    chunks_dir = output_dir / "_chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    chunks: list[dict] = []
    start = 0.0
    index = 0
    chunk_seconds = float(args.chunk_seconds)
    overlap = float(args.overlap_seconds)
    while start < duration:
        chunk_path = chunks_dir / f"chunk_{index:03d}{Path(source).suffix or '.mp4'}"
        length = min(chunk_seconds + (overlap if index else 0), duration - start)
        result = run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                str(max(start - (overlap if index else 0), 0)),
                "-i",
                source,
                "-t",
                str(length),
                "-c",
                "copy",
                str(chunk_path),
            ]
        )
        if result.returncode != 0:
            raise SystemExit(f"ffmpeg split failed for chunk {index}: {result.stderr.strip()}")
        chunks.append(
            {
                "index": index,
                "source": str(chunk_path),
                "offset_seconds": max(start - (overlap if index else 0), 0),
                "duration_seconds": length,
            }
        )
        index += 1
        start += chunk_seconds
    return chunks


def call_turboscribe(chunk: dict, chunk_output: Path, args: argparse.Namespace, skill_dir: Path) -> dict:
    driver = skill_dir / "scripts" / "turboscribe_driver.mjs"
    cmd = [
        "node",
        str(driver),
        "--input",
        str(chunk["source"]),
        "--output-dir",
        str(chunk_output),
        "--profile",
        args.turboscribe_profile,
        "--mode",
        args.turboscribe_mode,
    ]
    if args.manual_account_switch:
        cmd.append("--manual-account-switch")
    result = run(cmd, cwd=skill_dir)
    if result.returncode != 0:
        return {
            "ok": False,
            "reason": "turboscribe_driver_failed",
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    try:
        payload = json.loads(result.stdout.strip() or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "reason": "turboscribe_driver_invalid_json", "stdout": result.stdout}
    payload.setdefault("ok", True)
    return payload


def call_volcengine(source: str, output_dir: Path, args: argparse.Namespace, skill_dir: Path) -> None:
    volc = skill_dir / "scripts" / "volc_asr.py"
    cmd = [
        sys.executable,
        str(volc),
        "transcribe",
        "--input",
        source,
        "--output-dir",
        str(output_dir),
        "--calibration",
        args.calibration,
    ]
    if args.env_file:
        cmd.extend(["--env-file", args.env_file])
    if args.hotwords:
        cmd.extend(["--hotwords", args.hotwords])
    if args.context:
        cmd.extend(["--context", args.context])
    result = run(cmd, cwd=skill_dir)
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        raise SystemExit(f"Volcengine fallback failed: {stderr or stdout or 'no subprocess output'}")


def parse_srt_time(value: str) -> float:
    hh, mm, rest = value.replace(",", ".").split(":")
    return int(hh) * 3600 + int(mm) * 60 + float(rest)


def format_srt_time(seconds: float) -> str:
    milliseconds = int(round((seconds - int(seconds)) * 1000))
    whole = int(seconds)
    hh = whole // 3600
    mm = (whole % 3600) // 60
    ss = whole % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d},{milliseconds:03d}"


def normalize_turboscribe_outputs(chunks: list[dict], output_dir: Path, metadata: dict, args: argparse.Namespace) -> None:
    raw_dir = output_dir / "raw_response"
    raw_dir.mkdir(parents=True, exist_ok=True)
    segments: list[dict] = []
    transcript_lines: list[str] = []
    raw_payload = {"chunks": []}

    for chunk in chunks:
        chunk_output = Path(chunk["output_dir"])
        payload_path = chunk_output / "turboscribe_result.json"
        payload = json.loads(payload_path.read_text(encoding="utf-8")) if payload_path.exists() else {}
        raw_payload["chunks"].append(payload)

        text_path = Path(payload.get("text_path", chunk_output / "transcript.txt"))
        text = text_path.read_text(encoding="utf-8") if text_path.exists() else ""
        if text.strip():
            transcript_lines.append(text.strip())

        srt_path = Path(payload.get("srt_path", chunk_output / "transcript.srt"))
        if srt_path.exists():
            segments.extend(parse_srt_segments(srt_path, float(chunk["offset_seconds"])))
        elif text.strip():
            segments.append(
                {
                    "speaker": "Speaker 1",
                    "start_time": float(chunk["offset_seconds"]),
                    "end_time": float(chunk["offset_seconds"]) + float(chunk.get("duration_seconds") or 0),
                    "text": text.strip(),
                }
            )

    (raw_dir / "turboscribe.json").write_text(json.dumps(raw_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "segments.json").write_text(json.dumps(segments, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "raw_transcript.md").write_text("\n\n".join(transcript_lines).strip() + "\n", encoding="utf-8")
    (output_dir / "calibrated_transcript.md").write_text(
        "# Calibrated Transcript\n\nTurboScribe output preserved for downstream light/deep calibration.\n",
        encoding="utf-8",
    )
    metadata["completed_at_bjt"] = bjt_now()
    metadata["segment_count"] = len(segments)
    (output_dir / "job_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "calibration_report.md").write_text(
        "# Calibration Report\n\n"
        f"- Engine final: {metadata.get('engine_final')}\n"
        f"- Fallback reason: {metadata.get('fallback_reason') or 'none'}\n"
        f"- Timezone: {metadata.get('timezone')}\n"
        f"- Segments: {len(segments)}\n",
        encoding="utf-8",
    )


def parse_srt_segments(path: Path, offset: float) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    segments: list[dict] = []
    for block in text.replace("\r\n", "\n").split("\n\n"):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 2 or "-->" not in lines[1]:
            continue
        start_raw, end_raw = [part.strip() for part in lines[1].split("-->", 1)]
        body = " ".join(lines[2:]).strip()
        if not body:
            continue
        segments.append(
            {
                "speaker": "Speaker 1",
                "start_time": parse_srt_time(start_raw) + offset,
                "end_time": parse_srt_time(end_raw) + offset,
                "text": body,
            }
        )
    return segments


def transcribe(args: argparse.Namespace) -> None:
    skill_dir = Path(__file__).resolve().parents[1]
    output_dir = Path(args.output_dir) if args.output_dir else default_output_dir(args.input)
    output_dir.mkdir(parents=True, exist_ok=True)
    duration = probe_duration_seconds(args.input)
    metadata = {
        "engine_primary": "turboscribe" if args.engine in {"auto", "turboscribe"} else "volcengine",
        "engine_final": None,
        "fallback_reason": None,
        "turboscribe_profile": args.turboscribe_profile,
        "upload_approved": True,
        "timezone": "Asia/Shanghai",
        "media_duration_seconds": duration,
        "chunks": [],
        "started_at_bjt": bjt_now(),
        "completed_at_bjt": None,
    }

    if args.engine == "volcengine":
        call_volcengine(args.input, output_dir, args, skill_dir)
        return

    chunks = make_chunks(args.input, output_dir, duration, args)
    turboscribe_chunks: list[dict] = []
    failure: dict | None = None
    for chunk in chunks:
        chunk_output = output_dir / "_turboscribe" / f"chunk_{chunk['index']:03d}"
        chunk_output.mkdir(parents=True, exist_ok=True)
        result = call_turboscribe(chunk, chunk_output, args, skill_dir)
        chunk["output_dir"] = str(chunk_output)
        chunk["turboscribe_result"] = result
        metadata["chunks"].append(chunk)
        if not result.get("ok"):
            failure = result
            break
        (chunk_output / "turboscribe_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        turboscribe_chunks.append(chunk)

    if failure:
        metadata["fallback_reason"] = failure.get("reason", "turboscribe_failed")
        if args.engine == "turboscribe":
            metadata["engine_final"] = "turboscribe_failed"
            metadata["completed_at_bjt"] = bjt_now()
            (output_dir / "job_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
            raise SystemExit(f"TurboScribe failed: {metadata['fallback_reason']}")
        call_volcengine(args.input, output_dir, args, skill_dir)
        meta_path = output_dir / "job_metadata.json"
        if meta_path.exists():
            existing = json.loads(meta_path.read_text(encoding="utf-8"))
            existing.update(
                {
                    "engine_primary": "turboscribe",
                    "engine_final": "volcengine",
                    "fallback_reason": metadata["fallback_reason"],
                    "timezone": "Asia/Shanghai",
                }
            )
            meta_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        return

    metadata["engine_final"] = "turboscribe"
    normalize_turboscribe_outputs(turboscribe_chunks, output_dir, metadata, args)
    print(json.dumps({"status": "done", "engine": "turboscribe", "output_dir": str(output_dir)}, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Dual-engine ASR pipeline: TurboScribe first, Volcengine fallback")
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("transcribe")
    t.add_argument("--input", required=True)
    t.add_argument("--output-dir", default="")
    t.add_argument("--engine", choices=["auto", "turboscribe", "volcengine"], default="auto")
    t.add_argument("--approve-upload", action="store_true", help="backwards-compatible no-op; transcription uploads are allowed by default")
    t.add_argument("--turboscribe-profile", default="default")
    t.add_argument("--turboscribe-mode", choices=["whale", "dolphin", "cheetah"], default="whale")
    t.add_argument("--manual-account-switch", action="store_true")
    t.add_argument("--chunk-seconds", type=int, default=DEFAULT_CHUNK_SECONDS)
    t.add_argument("--overlap-seconds", type=int, default=DEFAULT_OVERLAP_SECONDS)
    t.add_argument("--env-file", default="")
    t.add_argument("--hotwords", default="")
    t.add_argument("--context", default="")
    t.add_argument("--calibration", choices=["auto", "raw", "light", "deep"], default="auto")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "transcribe":
        transcribe(args)


if __name__ == "__main__":
    main()
