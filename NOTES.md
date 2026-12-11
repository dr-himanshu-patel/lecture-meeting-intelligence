# Dev notes

## 2026-12-10
- The degradation number surprised me: 8% WER -> action recall 52%.
  Pattern extraction is brittle in exactly the places ASR is sloppy:
  trigger words, dates, task phrases.
- Owner accuracy staying at 100% is a design win worth keeping:
  validate owners against the known speaker list.
- Due dates: missing beats wrong. A mangled date becomes None and
  gets flagged, never guessed.
- Exact-match scoring is harsh under noise ("ethics status" vs
  "ethics approval status"). Noted in the guide; semantic matching
  is a v2 decision, not a silent fudge.
- Demo seed 7003 with noise is a good failure exhibit: one decision
  lost to a deleted "will", one action item lost to a filler
  insertion. Kept in the CLI example on purpose.
- TODO: AMI corpus + faster-whisper + pyannote, DER measurement,
  LLM extraction comparison, fuzzy date repair.
