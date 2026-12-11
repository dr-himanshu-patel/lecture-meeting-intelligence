# Lecture & Meeting Intelligence System

Independent portfolio project by Dr. Himanshu Patel (2026).

## Problem
Lectures and meetings produce hours of audio but few usable records. This project converts recordings into speaker-labelled transcripts, summaries, decisions, and action items.

## Approach
- Speech-to-text with faster-whisper
- Speaker diarization with pyannote.audio
- Structured LLM summarization: decisions, action items, open questions
- Benchmark on the AMI Meeting Corpus

## Evaluation
- Word Error Rate (WER)
- Diarization Error Rate (DER)
- Action-item precision/recall
- Summary quality rubric and processing latency

## Planned stack
Python, faster-whisper, pyannote.audio, FastAPI, Streamlit

## Status
In development. Sample outputs and evaluation reports will be added as the pipeline is built.
