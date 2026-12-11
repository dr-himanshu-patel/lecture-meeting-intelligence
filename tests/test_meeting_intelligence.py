"""Tests: WER correctness, extraction quality, ASR degradation.

Run: PYTHONPATH=src python -m unittest discover tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from meeting_intelligence import extract, make_corpus, word_error_rate
from meeting_intelligence.evaluate import run_evaluation


class TestMeetingIntelligence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics = run_evaluation()

    def test_wer_identical_text_is_zero(self):
        self.assertEqual(word_error_rate("we agree to ship it",
                                        "we agree to ship it"), 0.0)

    def test_wer_counts_substitution(self):
        wer = word_error_rate("submit by friday", "summit by friday")
        self.assertAlmostEqual(wer, 1 / 3, places=3)

    def test_clean_extraction_is_strong(self):
        clean = self.metrics["clean_transcript"]
        self.assertGreaterEqual(clean["action_f1"], 0.9)
        self.assertGreaterEqual(clean["decision_f1"], 0.9)

    def test_asr_noise_degrades_extraction(self):
        clean = self.metrics["clean_transcript"]["action_recall"]
        noisy = self.metrics["asr_noised_transcript"]["action_recall"]
        self.assertLess(noisy, clean)

    def test_extraction_recovers_owners(self):
        meeting = make_corpus(1)[0]
        got = extract(meeting.transcript)
        self.assertEqual(len(got["action_items"]), len(meeting.action_items))
        self.assertEqual({a["owner"] for a in got["action_items"]},
                         {a["owner"] for a in meeting.action_items})


if __name__ == "__main__":
    unittest.main()
