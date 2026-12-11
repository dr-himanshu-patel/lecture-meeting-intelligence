# Evaluation Report — Lecture & Meeting Intelligence

40 synthetic meetings with known decisions and action items. Simulated ASR error rate 8%, measured WER 8.0%.

| Metric | Clean transcript | ASR-noised transcript |
|---|---|---|
| Decision F1 | 1.000 | 0.556 |
| Action-item F1 | 1.000 | 0.610 |
| Action-item recall | 100.0% | 51.9% |
| Owner accuracy | 100.0% | 100.0% |
| Due-date accuracy | 100.0% | 83.3% |
| Latency/meeting | 0.103 ms | 0.096 ms |

## Reading the results

- Extraction is near-perfect on clean text and degrades with ASR
  noise, mostly through missed action items when key words are
  substituted or deleted.
- Owner accuracy stays high because names are distinctive tokens;
  due dates suffer first (Friday -> 'fry day').
- Implication: spend effort on ASR quality and on extraction that
  tolerates errors (fuzzy matching, LLM extraction), in that order.

## Limitations

- Synthetic meetings with explicit decision/action phrasing; real
  meetings are messier, with implicit commitments and crosstalk.
- ASR noise is simulated; no audio, no real diarization errors.
- Next step: AMI Meeting Corpus + faster-whisper + pyannote,
  same evaluation harness.
