import json, shutil, tempfile, time, unittest, wave
from pathlib import Path
from unittest.mock import patch
import app, creative_pipeline as pipeline, narrator, piece_meter, metrics_view, editorial


class AudioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for module in (app, narrator):
            change = patch.object(module, "DB_PATH", self.root / "test.db")
            change.start()
            self.addCleanup(change.stop)
        self.scenes = [dict(title="Cena", start=i * 5, duration=5) for i in range(4)]

    def test_no_billing_by_default_and_no_title_reading(self):
        spec = dict(caption="Texto", scenes=self.scenes)
        director = dict(narration=["Cena"] * 4)
        pipeline.apply_audio(spec, director, "off")
        self.assertNotIn("narration", spec)
        with self.assertRaises(ValueError):
            pipeline.apply_audio(spec, director, "marin")
        director["narration"] = ["Uma explicação da ação."] * 4
        pipeline.apply_audio(spec, director, "cedar")
        self.assertIn("gerada por IA", spec["caption"])
        self.assertEqual(spec["speaker"], "cedar")
        with self.assertRaises(ValueError):
            pipeline.apply_audio(spec, dict(block_reason="sem evidência"), "marin")

    def test_reviewer(self):
        for verdict, defect, want in [
            ("pass", "corte", False),
            ("revise", "nenhum", False),
            ("revise", "ilegivel", True),
        ]:
            review = dict(verdict=verdict, video_defect=defect, issues=["quadro 2"])
            self.assertEqual(
                pipeline.needs_new_video(review, dict(files=["film"])), want
            )
            self.assertFalse(pipeline.needs_new_video(review, dict(files=[])))

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required")
    def test_mixer_and_voice_cache(self):
        spec = dict(duration=20, scenes=self.scenes)
        with patch("narrator.synth", return_value=b"\0\0" * 24000 * 18) as voice:
            path = narrator.soundtrack(spec, 1, self.root)
            with wave.open(str(path)) as f:
                self.assertEqual(f.getnframes(), 20 * 48000)
                self.assertTrue(any(f.readframes(48000)))
            voice.assert_not_called()
            spec.update(narration=["Teste."], speaker="marin")
            for _ in range(2):
                with wave.open(str(narrator.soundtrack(spec, 1, self.root))) as f:
                    self.assertAlmostEqual(
                        f.getnframes() / f.getframerate(), 20, places=2
                    )
            voice.assert_called_once()

    def test_usage_cache_and_resets(self):
        reset = int(time.time()) + 3600

        def windows(h, w, r):
            return {"300": dict(reset=reset, used=h), "10080": dict(reset=r, used=w)}

        with patch(
            "piece_meter.reading",
            side_effect=[windows(10, 20, reset), windows(13, 0, reset + 10)],
        ):
            piece_meter.begin(42)
            editorial.usage(
                "copy",
                "test",
                json.dumps(
                    dict(
                        type="turn.completed",
                        usage=dict(
                            input_tokens=100, cached_input_tokens=70, output_tokens=5
                        ),
                    )
                ),
            )
            piece_meter.end()
        row = metrics_view.read(self.root)[42]
        self.assertEqual(
            (row["inputs"] + row["outputs"], row["cached"], row["h"], row["w"]),
            (105, 70, 3, None),
        )
