"""Synthetic meeting transcripts with known decisions and action items.

I teach and sit in a lot of project meetings, so the shape here is
familiar: a few speakers, some discussion, a decision or two, and
action items with owners and deadlines that everyone forgets by Friday.

Ground truth is recorded at generation time. ASR noise is applied
separately (asr.py) so extraction can be evaluated on clean vs
errorful transcripts — that degradation curve is the interesting part.

TODO: run the same harness on AMI Meeting Corpus transcripts.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

SPEAKERS = ["Himanshu", "Daryl", "Merlin", "Hongyu", "Priya"]
TOPICS = ["the capstone rubric", "the grant budget", "lab scheduling",
          "the new course outline", "student feedback", "the dataset release"]
TASKS = ["update the rubric document", "draft the budget table",
         "book the lab for next week", "review the course outline",
         "compile student feedback", "prepare the dataset release notes",
         "send the meeting summary", "check the ethics approval status"]
DECISIONS = ["adopt the revised rubric for this term",
             "submit the grant application in January",
             "move the lab session to Thursday",
             "approve the course outline as drafted",
             "release the dataset after ethics approval"]
DUE = ["Friday", "Monday", "next week", "January 15", "end of term"]
FILLER = [
    "I think that makes sense given the timeline.",
    "We saw something similar last term and it worked well.",
    "Let me think about the workload implications here.",
    "The students have been asking about this quite a bit.",
    "That depends on what the department decides.",
    "We should keep the scope realistic for one term.",
]


@dataclass
class Meeting:
    meeting_id: str
    turns: list[tuple[str, str]] = field(default_factory=list)  # (speaker, text)
    decisions: list[str] = field(default_factory=list)
    action_items: list[dict] = field(default_factory=list)  # task, owner, due

    @property
    def transcript(self) -> str:
        return "\n".join(f"{s}: {t}" for s, t in self.turns)

    @property
    def spoken_text(self) -> str:
        return " ".join(t for _, t in self.turns)


def make_meeting(seed: int) -> Meeting:
    rng = random.Random(seed)
    speakers = rng.sample(SPEAKERS, k=rng.choice([3, 4]))
    topic = rng.choice(TOPICS)
    meeting = Meeting(meeting_id=f"meeting-{seed}")

    meeting.turns.append((speakers[0],
                          f"Thanks everyone, today we need to discuss {topic}."))
    for _ in range(rng.randint(3, 6)):
        meeting.turns.append((rng.choice(speakers), rng.choice(FILLER)))

    # Decisions: stated explicitly, the way good meetings do it.
    for decision in rng.sample(DECISIONS, k=rng.choice([1, 2])):
        speaker = rng.choice(speakers)
        phrasing = rng.choice([
            f"We have decided to {decision}.",
            f"Decision: we will {decision}.",
            f"So we agree to {decision}.",
        ])
        meeting.turns.append((speaker, phrasing))
        meeting.decisions.append(decision)

    # Action items with owner and due date.
    for task in rng.sample(TASKS, k=rng.choice([2, 3])):
        owner = rng.choice(speakers)
        due = rng.choice(DUE)
        assigner = rng.choice([s for s in speakers if s != owner] or speakers)
        phrasing = rng.choice([
            f"{owner}, can you {task} by {due}?",
            f"Action item: {owner} will {task} by {due}.",
            f"{owner} to {task} by {due}, please.",
        ])
        meeting.turns.append((assigner, phrasing))
        meeting.action_items.append({"task": task, "owner": owner, "due": due})

    meeting.turns.append((speakers[0], "Thanks all, let us wrap up here."))
    return meeting


def make_corpus(n: int = 40, seed_base: int = 7000) -> list[Meeting]:
    return [make_meeting(seed_base + i) for i in range(n)]
