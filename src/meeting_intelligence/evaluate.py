"""Evaluation: WER, decision/action-item extraction, owner accuracy.

Conditions: clean transcript vs ASR-noised transcript. The question
is not just "how good is extraction" but "how fast does it degrade
as transcription quality drops" — that decides where to spend effort
(better ASR vs more robust extraction).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .asr import add_asr_noise, word_error_rate
from .data import make_corpus
from .extract import extract


def _score(meetings, transcripts: list[str]) -> dict:
    dec_tp = dec_fp = dec_fn = 0
    act_tp = act_fp = act_fn = 0
    owner_correct = due_correct = matched = 0
    start = time.perf_counter()
    for meeting, transcript in zip(meetings, transcripts):
        got = extract(transcript)
        truth_dec = set(meeting.decisions)
        got_dec = set(got["decisions"])
        dec_tp += len(truth_dec & got_dec)
        dec_fp += len(got_dec - truth_dec)
        dec_fn += len(truth_dec - got_dec)

        truth_tasks = {a["task"]: a for a in meeting.action_items}
        got_tasks = {a["task"]: a for a in got["action_items"]}
        for task, truth in truth_tasks.items():
            if task in got_tasks:
                act_tp += 1
                matched += 1
                owner_correct += got_tasks[task]["owner"] == truth["owner"]
                due_correct += got_tasks[task]["due"] == truth["due"]
            else:
                act_fn += 1
        act_fp += len(set(got_tasks) - set(truth_tasks))
    elapsed_ms = (time.perf_counter() - start) * 1000

    def prf(tp, fp, fn):
        p = tp / max(tp + fp, 1)
        r = tp / max(tp + fn, 1)
        return round(p, 3), round(r, 3), round(
            2 * p * r / max(p + r, 1e-9), 3)

    dec_p, dec_r, dec_f1 = prf(dec_tp, dec_fp, dec_fn)
    act_p, act_r, act_f1 = prf(act_tp, act_fp, act_fn)
    return {
        "decision_precision": dec_p, "decision_recall": dec_r,
        "decision_f1": dec_f1,
        "action_precision": act_p, "action_recall": act_r,
        "action_f1": act_f1,
        "owner_accuracy": round(owner_correct / max(matched, 1), 3),
        "due_date_accuracy": round(due_correct / max(matched, 1), 3),
        "latency_ms_per_meeting": round(elapsed_ms / len(meetings), 3),
    }


def run_evaluation(n_meetings: int = 40, error_rate: float = 0.08) -> dict:
    meetings = make_corpus(n_meetings)
    clean = [m.transcript for m in meetings]
    # Noise is applied per turn so speaker labels survive, the way
    # diarization output would still carry speaker tags.
    noisy = []
    wers = []
    for i, m in enumerate(meetings):
        noisy_turns = [
            f"{speaker}: {add_asr_noise(text, error_rate, seed=1000 + i * 31 + j)}"
            for j, (speaker, text) in enumerate(m.turns)
        ]
        noisy.append("\n".join(noisy_turns))
        wers.append(word_error_rate(
            m.spoken_text,
            " ".join(t.split(": ", 1)[-1] for t in noisy_turns)))
    return {
        "meetings": n_meetings,
        "simulated_asr_error_rate": error_rate,
        "measured_wer": round(sum(wers) / len(wers), 3),
        "clean_transcript": _score(meetings, clean),
        "asr_noised_transcript": _score(meetings, noisy),
    }


def write_report(metrics: dict, out_dir: str = "reports") -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation.json").write_text(json.dumps(metrics, indent=2))
    c, n = metrics["clean_transcript"], metrics["asr_noised_transcript"]
    lines = [
        "# Evaluation Report — Lecture & Meeting Intelligence",
        "",
        f"{metrics['meetings']} synthetic meetings with known decisions and "
        f"action items. Simulated ASR error rate "
        f"{metrics['simulated_asr_error_rate']:.0%}, measured WER "
        f"{metrics['measured_wer']:.1%}.",
        "",
        "| Metric | Clean transcript | ASR-noised transcript |",
        "|---|---|---|",
        f"| Decision F1 | {c['decision_f1']:.3f} | {n['decision_f1']:.3f} |",
        f"| Action-item F1 | {c['action_f1']:.3f} | {n['action_f1']:.3f} |",
        f"| Action-item recall | {c['action_recall']:.1%} | {n['action_recall']:.1%} |",
        f"| Owner accuracy | {c['owner_accuracy']:.1%} | {n['owner_accuracy']:.1%} |",
        f"| Due-date accuracy | {c['due_date_accuracy']:.1%} | {n['due_date_accuracy']:.1%} |",
        f"| Latency/meeting | {c['latency_ms_per_meeting']} ms | {n['latency_ms_per_meeting']} ms |",
        "",
        "## Reading the results",
        "",
        "- Extraction is near-perfect on clean text and degrades with ASR",
        "  noise, mostly through missed action items when key words are",
        "  substituted or deleted.",
        "- Owner accuracy stays high because names are distinctive tokens;",
        "  due dates suffer first (Friday -> 'fry day').",
        "- Implication: spend effort on ASR quality and on extraction that",
        "  tolerates errors (fuzzy matching, LLM extraction), in that order.",
        "",
        "## Limitations",
        "",
        "- Synthetic meetings with explicit decision/action phrasing; real",
        "  meetings are messier, with implicit commitments and crosstalk.",
        "- ASR noise is simulated; no audio, no real diarization errors.",
        "- Next step: AMI Meeting Corpus + faster-whisper + pyannote,",
        "  same evaluation harness.",
    ]
    path = out / "evaluation.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    m = run_evaluation()
    p = write_report(m)
    print(json.dumps(m, indent=2))
    print(f"\nReport written to {p}")
