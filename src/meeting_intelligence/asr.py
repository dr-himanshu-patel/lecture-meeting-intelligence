"""Simulated ASR errors and word error rate (WER).

Real pipeline: audio -> faster-whisper -> diarization -> transcript.
Here I simulate the transcript degradation directly: word substitutions
from a confusable list, deletions, and filler insertions, at a target
error rate. WER is computed with Levenshtein distance over words,
the standard ASR metric.
"""
from __future__ import annotations

import random

CONFUSABLES = {
    "rubric": "rubbish", "grant": "grand", "lab": "lap", "course": "coarse",
    "dataset": "data set", "ethics": "ethnic", "budget": "budge",
    "Friday": "fry day", "Monday": "mundane", "review": "preview",
    "release": "re lease", "approve": "a prove", "submit": "summit",
}
FILLERS = ["uh", "um", "like", "you know"]


def add_asr_noise(text: str, error_rate: float = 0.08,
                  seed: int = 0) -> str:
    rng = random.Random(seed)
    out: list[str] = []
    for word in text.split():
        roll = rng.random()
        bare = word.strip(".,:!?")
        if roll < error_rate * 0.5 and bare in CONFUSABLES:
            out.append(word.replace(bare, CONFUSABLES[bare]))
        elif roll < error_rate * 0.8:
            continue  # deletion
        elif roll < error_rate:
            out.append(rng.choice(FILLERS))
            out.append(word)
        else:
            out.append(word)
    return " ".join(out)


def word_error_rate(reference: str, hypothesis: str) -> float:
    ref = reference.lower().split()
    hyp = hypothesis.lower().split()
    if not ref:
        return 0.0
    # Levenshtein over word sequences.
    dp = list(range(len(hyp) + 1))
    for i, ref_word in enumerate(ref, start=1):
        prev, dp[0] = dp[0], i
        for j, hyp_word in enumerate(hyp, start=1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1,          # deletion
                        dp[j - 1] + 1,      # insertion
                        prev + (ref_word != hyp_word))  # substitution
            prev = cur
    return dp[len(hyp)] / len(ref)
