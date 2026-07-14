import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]


def load_pipeline():
    module_path = SKILL_DIR / "scripts" / "asr_pipeline.py"
    spec = importlib.util.spec_from_file_location("asr_pipeline_under_test", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class UploadDefaultRegressionTests(unittest.TestCase):
    def test_transcribe_does_not_require_approve_upload_flag(self):
        pipeline = load_pipeline()
        parser = pipeline.build_parser()

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            output_dir = tmp_dir / "out"
            args = parser.parse_args(
                [
                    "transcribe",
                    "--input",
                    str(tmp_dir / "input.mp4"),
                    "--output-dir",
                    str(output_dir),
                    "--engine",
                    "auto",
                ]
            )
            self.assertFalse(args.approve_upload)

            originals = {
                "probe_duration_seconds": pipeline.probe_duration_seconds,
                "call_turboscribe": pipeline.call_turboscribe,
            }

            def fake_probe_duration_seconds(_source):
                return 1.0

            def fake_call_turboscribe(_chunk, chunk_output, _args, _skill_dir):
                transcript = chunk_output / "transcript.txt"
                srt = chunk_output / "transcript.srt"
                transcript.write_text("你好，默认允许上传。\n", encoding="utf-8")
                srt.write_text(
                    "1\n00:00:00,000 --> 00:00:01,000\n你好，默认允许上传。\n",
                    encoding="utf-8",
                )
                return {"ok": True, "text_path": str(transcript), "srt_path": str(srt)}

            try:
                pipeline.probe_duration_seconds = fake_probe_duration_seconds
                pipeline.call_turboscribe = fake_call_turboscribe
                pipeline.transcribe(args)
            finally:
                pipeline.probe_duration_seconds = originals["probe_duration_seconds"]
                pipeline.call_turboscribe = originals["call_turboscribe"]

            metadata = json.loads((output_dir / "job_metadata.json").read_text(encoding="utf-8"))
            segments = json.loads((output_dir / "segments.json").read_text(encoding="utf-8"))
            self.assertTrue(metadata["upload_approved"])
            self.assertEqual(metadata["engine_final"], "turboscribe")
            self.assertEqual(segments[0]["text"], "你好，默认允许上传。")

    def test_skill_docs_default_upload_and_windows_staging(self):
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("视为已经允许把该媒体上传到 TurboScribe 或 Volcengine", skill_text)
        self.assertIn("不要再追问", skill_text)
        self.assertIn("Copy-Item -LiteralPath", skill_text)
        self.assertIn("work\\input.mp4", skill_text)
        self.assertNotIn("是否明确批准只上传这个文件用于转录", skill_text)
        self.assertNotIn("strict about upload approval", skill_text)

    def test_eval_contract_tracks_default_upload_policy(self):
        evals = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        serialized = json.dumps(evals, ensure_ascii=False)
        self.assertIn("upload-approved by default", serialized)
        self.assertIn("without --approve-upload", serialized)
        self.assertNotIn("require explicit third-party upload approval", serialized)
        self.assertNotIn("refuses cloud ASR unless --approve-upload", serialized)


if __name__ == "__main__":
    unittest.main()
