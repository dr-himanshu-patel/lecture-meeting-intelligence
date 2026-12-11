# Technical Guide — Lecture & Meeting Intelligence

*Engineering deep-dive. Short version: [ABSTRACT_OVERVIEW.md](ABSTRACT_OVERVIEW.md).
Diagrams: [ARCHITECTURE.md](ARCHITECTURE.md).*

## 1. Pipeline and where it breaks

Meeting intelligence is a chain: audio → ASR → diarization →
extraction → summary. Errors compound along the chain, but they are
usually evaluated only at the end ("the summary looks good") or only
at the start (WER). This project evaluates the middle: given a known
WER, how much extraction quality survives?

## 2. Synthetic meetings

`data.py` generates 40 meetings: 3–4 speakers, discussion filler,
1–2 decisions and 2–3 action items stated in three phrasing variants
each, owners and due dates recorded as ground truth. Explicit
phrasing makes clean-text extraction trivially perfect — deliberately.
The experiment is about degradation, so the clean baseline should be
a ceiling, not a challenge.

## 3. ASR noise model and WER

`asr.py` applies three error types at a target rate (8% default):
confusable substitutions (grant→grand, Friday→fry day, rubric→
rubbish), deletions, and filler insertions (uh, um, like). Speaker
labels are preserved, modelling diarization output that still carries
tags. WER is computed by word-level Levenshtein distance; measured
WER matches the 8% target. Real ASR errors are acoustically driven
and bursty; this model is smoother, so real degradation at the same
WER is probably worse.

## 4. Extraction design

Pattern-based extraction over speaker turns (`extract.py`):

- Decision patterns: "We have decided to…", "Decision: we will…",
  "we agree to…"
- Action patterns: "X, can you … by …?", "Action item: X will …",
  "X to … by …, please."
- Owner must be a known speaker name — this one check keeps owner
  accuracy at 100% even under noise, because names rarely collide
  with confusables.
- Due dates are validated against known forms; a mangled date
  becomes `None` rather than a wrong date. Missing beats wrong when
  people plan around the output.

Production swap: LLM extraction with structured output behind the
same interface, judged by the same harness.

## 5. Results: the degradation curve

| Metric | Clean | WER 8% |
|---|---|---|
| Decision precision / recall / F1 | 1.00 / 1.00 / 1.000 | 0.64 / 0.49 / 0.556 |
| Action precision / recall / F1 | 1.00 / 1.00 / 1.000 | 0.74 / 0.52 / 0.610 |
| Owner accuracy | 100% | 100% |
| Due-date accuracy | 100% | 83% |

Failure anatomy: deletions of trigger words ("Decision: we submit…"
after "will" is deleted) kill whole items; substitutions inside task
phrases ("grand application") break exact task matching; filler
insertions ("Action item: you know Hongyu will…") break owner
patterns. Recall suffers more than precision — the system goes quiet
rather than hallucinating, which is the safer failure direction.

Engineering implication: at realistic WER, pattern extraction loses
half the commitments. The fixes, in order: better ASR (larger
Whisper model, domain vocabulary), error-tolerant extraction (fuzzy
matching or LLM), and confidence flags so a human reviews the
uncertain remainder.

## 6. Running it

```bash
PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003
PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003 --asr-noise
PYTHONPATH=src python -m meeting_intelligence.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

Standard library only, Python 3.10+.

## 7. Limitations and next steps

- Explicit synthetic phrasing; real commitments are often implicit
  ("I'll look into it") and spread across turns.
- Simulated ASR; no audio, no diarization error rate (DER), no
  crosstalk or accents.
- Exact-match scoring is strict: "check the ethics status" vs ground
  truth "check the ethics approval status" counts as a miss, though a
  human would accept it. Semantic matching would raise noisy scores.
- Next: AMI Meeting Corpus, faster-whisper + pyannote (measure WER
  and DER for real), LLM extraction comparison, fuzzy due-date repair.
