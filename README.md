# Lecture & Meeting Intelligence

Every meeting ends with decisions and action items, and by Friday
half of them are forgotten. I teach and supervise capstone teams, so
I built the pipeline that turns a transcript into a structured
summary — and measured how badly transcription errors hurt it.

> **Read first:** [Abstract Overview](docs/ABSTRACT_OVERVIEW.md) ·
> [Technical Guide](docs/TECHNICAL_GUIDE.md) ·
> [Architecture & Diagrams](docs/ARCHITECTURE.md) ·
> [Evaluation Report](reports/evaluation.md) · [Dev Notes](NOTES.md)

## What it does

- 40 synthetic meetings with speaker turns, known decisions, and
  action items (task, owner, due date) recorded as ground truth
- Simulated ASR errors (substitutions like grant→grand, deletions,
  filler insertions) with proper **word error rate** measurement
- Extraction of decisions and action items from speaker turns,
  rendered as a meeting summary
- Evaluation on clean vs ASR-noised transcripts: decision/action
  precision, recall, F1, owner accuracy, due-date accuracy

## Results

| Metric | Clean transcript | ASR-noised (WER 8%) |
|---|---|---|
| Decision F1 | 1.000 | 0.556 |
| Action-item F1 | 1.000 | 0.610 |
| Action-item recall | 100% | 52% |
| Owner accuracy | 100% | 100% |
| Due-date accuracy | 100% | 83% |

The headline: **an 8% word error rate destroys half the action
items** for pattern-based extraction. Owners survive (names are
distinctive), due dates suffer first ("Friday" → "fry day").
That degradation curve is the argument for investing in ASR quality
and error-tolerant (LLM-based) extraction. Details in the
[evaluation report](reports/evaluation.md).

Caveats: synthetic meetings with explicit phrasing, simulated ASR.
Next step is AMI Meeting Corpus + faster-whisper + diarization,
same harness. See [limitations](docs/TECHNICAL_GUIDE.md#7-limitations-and-next-steps).

## Quick start

No third-party packages required (Python 3.10+).

```bash
PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003
PYTHONPATH=src python -m meeting_intelligence.cli --seed 7003 --asr-noise
PYTHONPATH=src python -m meeting_intelligence.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

## Repository layout

```
src/meeting_intelligence/
  data.py      Synthetic meetings + ground truth
  asr.py       ASR noise simulation + word error rate
  extract.py   Decision/action-item extraction + summary rendering
  evaluate.py  Clean vs noised evaluation, report generation
  cli.py       Transcript -> summary demo
docs/          Abstract overview, technical guide, architecture diagrams
reports/       Generated evaluation report (Markdown + JSON)
tests/         WER, extraction quality, degradation tests
```

## Notes / TODO

- Real audio path: faster-whisper transcription, pyannote diarization.
- LLM extraction with structured output, judged by this same harness.
- Fuzzy due-date repair ("fry day" -> Friday) with confidence flags.

## License

MIT
