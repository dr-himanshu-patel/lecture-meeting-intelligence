"""Demo: one meeting transcript -> summary with decisions and actions.

Usage:
    PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003
    PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003 --asr-noise
"""
from __future__ import annotations

import argparse

from .asr import add_asr_noise, word_error_rate
from .data import make_meeting
from .extract import extract, summarize


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7003)
    parser.add_argument("--asr-noise", action="store_true",
                        help="simulate ASR errors before extraction")
    args = parser.parse_args()

    meeting = make_meeting(args.seed)
    transcript = meeting.transcript
    if args.asr_noise:
        noisy_turns = [
            f"{s}: {add_asr_noise(t, 0.08, seed=1000 + j)}"
            for j, (s, t) in enumerate(meeting.turns)
        ]
        transcript = "\n".join(noisy_turns)
        wer = word_error_rate(
            meeting.spoken_text,
            " ".join(t.split(": ", 1)[-1] for t in noisy_turns))
        print(f"(simulated ASR transcript, WER {wer:.1%})\n")

    print(transcript)
    print()
    print(summarize(meeting.meeting_id, extract(transcript)))


if __name__ == "__main__":
    main()
