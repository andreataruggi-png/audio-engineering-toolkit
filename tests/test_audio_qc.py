import math
import tempfile
import unittest
import wave
from pathlib import Path

from audio_qc import analyse_wav, dbfs, decode_pcm


class AudioQCTest(unittest.TestCase):
    def create_sine(self, path: Path, amplitude: float, duration: float = 1.0) -> None:
        sample_rate = 48_000
        samples = []
        for frame in range(int(sample_rate * duration)):
            value = amplitude * math.sin(2.0 * math.pi * 1_000 * frame / sample_rate)
            samples.append(int(round(value * 32_767)))
        payload = b"".join(sample.to_bytes(2, "little", signed=True) for sample in samples)
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(payload)

    def test_dbfs(self):
        self.assertEqual(dbfs(1.0), 0.0)
        self.assertAlmostEqual(dbfs(0.5), -6.0206, places=3)
        self.assertIsNone(dbfs(0.0))

    def test_decode_24_bit_pcm(self):
        samples = (-8_388_608, -1, 0, 1, 8_388_607)
        payload = b"".join(sample.to_bytes(3, "little", signed=True) for sample in samples)
        self.assertEqual(tuple(decode_pcm(payload, 3)), samples)

    def test_half_scale_sine_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tone.wav"
            self.create_sine(path, amplitude=0.5)
            report = analyse_wav(path)
        self.assertEqual(report.channels, 1)
        self.assertEqual(report.sample_rate_hz, 48_000)
        self.assertEqual(report.bit_depth, 16)
        self.assertAlmostEqual(report.duration_seconds, 1.0, places=3)
        self.assertAlmostEqual(report.sample_peak_dbfs, -6.021, places=2)
        self.assertAlmostEqual(report.rms_dbfs, -9.031, places=2)
        self.assertEqual(report.clipped_samples, 0)

    def test_clipping_detection(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "clipped.wav"
            payload = b"".join(sample.to_bytes(2, "little", signed=True) for sample in (0, 32_767, -32_768, 0))
            with wave.open(str(path), "wb") as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(48_000)
                wav_file.writeframes(payload)
            report = analyse_wav(path)
        self.assertEqual(report.clipped_samples, 2)


if __name__ == "__main__":
    unittest.main()

