import unittest
from pathlib import Path

from batch_convert import build_command as build_conversion_command
from voice_dataset_prep import build_command as build_voice_command, build_filter


class FFmpegCommandTest(unittest.TestCase):
    def test_conversion_is_non_destructive_by_default(self):
        command = build_conversion_command(
            "ffmpeg", Path("input.wav"), Path("output.wav"),
            "wav", 48_000, 24, 1, False,
        )
        self.assertIn("-n", command)
        self.assertNotIn("-y", command)
        self.assertIn("pcm_s24le", command)
        self.assertIn("48000", command)

    def test_voice_command_is_mono_24_bit_pcm(self):
        command = build_voice_command(
            "ffmpeg", Path("raw.wav"), Path("clean.wav"), 48_000,
            -50.0, False, -23.0, 20, False,
        )
        self.assertIn("-ac", command)
        self.assertIn("1", command)
        self.assertIn("pcm_s24le", command)
        filter_text = " ".join(command)
        self.assertIn("silenceremove", filter_text)
        self.assertEqual(filter_text.count("areverse"), 2)
        self.assertIn("adelay=20ms", filter_text)

    def test_normalization_must_be_enabled(self):
        self.assertNotIn("loudnorm", build_filter(-50.0, False, -23.0))
        self.assertIn("loudnorm", build_filter(-50.0, True, -23.0))


if __name__ == "__main__":
    unittest.main()
