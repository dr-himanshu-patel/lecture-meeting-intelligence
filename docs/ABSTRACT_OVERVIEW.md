# Abstract Overview — Lecture & Meeting Intelligence

*For hiring managers and non-specialist readers. Technical detail:
[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md). Diagrams:
[ARCHITECTURE.md](ARCHITECTURE.md).*

## The problem

Lectures and meetings produce decisions and commitments that live
only in people's memory. AI meeting assistants promise to fix this:
transcribe the audio, identify speakers, and extract who agreed to
do what by when. The weak link is transcription quality. Speech
recognition makes errors — "grant" becomes "grand", "Friday" becomes
"fry day", words disappear — and every downstream extraction inherits
those errors.

## What I built

A small, measured version of the meeting-intelligence pipeline:

1. **Meetings with known answers** — 40 synthetic meetings with
   speaker turns, decisions, and action items (task, owner, due
   date) recorded as ground truth.
2. **Simulated transcription errors** — word substitutions, deletions,
   and filler insertions at a realistic error rate, with word error
   rate (WER) computed the standard way.
3. **Extraction** — decisions and action items pulled from speaker
   turns and rendered as a clean meeting summary.
4. **Degradation measurement** — the same extraction scored on clean
   transcripts and on errorful ones, so the cost of ASR errors is a
   number, not a guess.

## What the numbers say

On clean text, extraction is perfect. At an **8% word error rate** —
typical for real speech recognition — action-item recall falls to
**52%** and decision F1 to **0.56**. Owner names survive (they are
distinctive), but due dates break first. The practical lesson:
meeting AI quality is bought first with better transcription, then
with extraction that tolerates errors. Any vendor demo on clean
transcripts is hiding the hard part.

## Caveats

Synthetic meetings speak in explicit "Decision:" and "Action item:"
phrasing; real meetings are messier, with implicit commitments and
crosstalk. ASR noise is simulated, not from a real recognizer. The
repo states the next step plainly: AMI Meeting Corpus audio,
faster-whisper transcription, speaker diarization, same evaluation.

## About the author

I'm Himanshu Patel — PhD in computer vision/ML, instructor in AI &
Data Analytics at Saskatchewan Polytechnic. Between lectures,
capstone supervision, and project meetings, I generate exactly the
kind of commitments this tool tracks. Fifth in a series of portfolio
projects on evaluation and guardrails around AI systems.
