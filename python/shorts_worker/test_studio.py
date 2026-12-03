"""Pipeline checks that can run without Blender."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from shorts_worker.female_voice import PITCH_FLOOR_HZ, select_piper_female
from shorts_worker.studio import render_picture, render_studio


SHADOW = {
    "title": "Why shadows grow",
    "scenes": [
        {
            "visual": "shadow",
            "stage": 0,
            "kicker": "light",
            "heading": "A high light",
            "narration": "When the light is high above the post, the shadow on the ground stays short.",
        },
        {
            "visual": "shadow",
            "stage": 1,
            "kicker": "light",
            "heading": "The light drops",
            "narration": "The light then moves down toward the horizon.",
        },
        {
            "visual": "shadow",
            "stage": 2,
            "kicker": "light",
            "heading": "A longer block",
            "narration": "The post blocks a longer stretch of that light, so the shadow reaches farther.",
        },
        {
            "visual": "shadow",
            "stage": 3,
            "kicker": "light",
            "heading": "A longer shadow",
            "narration": "A lower light makes a longer shadow.",
        },
    ],
}


class StudioTests(unittest.TestCase):
    def test_refuses_a_folder_that_only_has_male_or_espeak_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "en_US-ryan-medium.onnx").write_bytes(b"not-a-voice")
            (root / "en-us+female2.onnx").write_bytes(b"not-a-voice")
            previous = os.environ.get("SHORTS_VOICE_DIR")
            os.environ["SHORTS_VOICE_DIR"] = str(root)
            try:
                with self.assertRaises(RuntimeError) as caught:
                    select_piper_female()
            finally:
                if previous is None:
                    os.environ.pop("SHORTS_VOICE_DIR", None)
                else:
                    os.environ["SHORTS_VOICE_DIR"] = previous
        message = str(caught.exception)
        self.assertIn("eSpeak was not used", message)
        self.assertIn("A male voice was not used", message)

    def test_lessac_measures_as_a_female_pitch(self) -> None:
        voice = select_piper_female()
        self.assertEqual(voice.model_id, "en_US-lessac-medium")
        self.assertEqual(voice.gender, "F")
        self.assertTrue(voice.language.startswith("en"))
        self.assertGreaterEqual(voice.pitch_hz, PITCH_FLOOR_HZ)
        self.assertNotIn("female2", voice.model_id)

    def test_missing_blender_does_not_invent_a_picture(self) -> None:
        from shorts_worker import studio

        original = studio.find_blender
        studio.find_blender = lambda: None
        previous = os.environ.pop("SHORTS_STUDIO_FIXTURE", None)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(RuntimeError) as caught:
                    render_picture({"scenes": []}, Path(tmp), 16)
        finally:
            studio.find_blender = original
            if previous is not None:
                os.environ["SHORTS_STUDIO_FIXTURE"] = previous
        self.assertIn("Blender", str(caught.exception))
        self.assertIn("not rendered", str(caught.exception))

    def test_fixture_pipeline_mixes_voice_captions_and_music(self) -> None:
        os.environ["SHORTS_STUDIO_FIXTURE"] = "1"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                result = render_studio(SHADOW, Path(tmp))
                self.assertTrue(result["ok"])
                self.assertEqual(result["voice"]["gender"], "F")
                self.assertEqual(result["voice"]["id"], "en_US-lessac-medium")
                self.assertNotIn("espeak", " ".join(result["tools"]))
                self.assertIn("fixture", result["tools"])
                probe = result["probe"]
                self.assertEqual(probe["width"], 1080)
                self.assertEqual(probe["height"], 1920)
                self.assertTrue(probe["hasAudio"])
                self.assertGreaterEqual(probe["durationSec"], 15)
                self.assertLessEqual(probe["durationSec"], 45)
                self.assertIsNotNone(probe["maxVolumeDb"])
                self.assertLessEqual(probe["maxVolumeDb"], -1)
                self.assertLessEqual(probe["meanVolumeDb"], -8)
                captions = Path(result["captionsPath"]).read_text(encoding="utf-8")
                cues = [block for block in captions.split("\n\n") if block.strip()]
                self.assertGreaterEqual(len(cues), 4)
                self.assertTrue((Path(tmp) / "score.wav").exists())
                self.assertIn("When", captions)
        finally:
            os.environ.pop("SHORTS_STUDIO_FIXTURE", None)


if __name__ == "__main__":
    unittest.main()
