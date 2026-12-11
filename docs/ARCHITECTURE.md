# Architecture — Lecture & Meeting Intelligence

Diagrams are Mermaid; GitHub renders them natively.

## 1. System block diagram

```mermaid
flowchart TB
    subgraph Input["Meeting input"]
        AUDIO["Audio (production)<br/>lecture / meeting recording"]
        SYNTH["Synthetic meetings (this repo)<br/>speaker turns + ground truth"]
    end

    subgraph Transcribe["Transcription"]
        ASR["ASR: faster-whisper<br/>(simulated noise here)"]
        DIAR["Diarization: who spoke when<br/>(speaker labels here)"]
        WER["WER measurement"]
    end

    subgraph Understand["Understanding"]
        EXTRACT["Decision + action-item extraction"]
        SUMMARY["Structured summary<br/>decisions, owners, due dates"]
    end

    EVAL["Evaluation harness<br/>clean vs noised, P/R/F1"]

    AUDIO --> ASR --> DIAR
    SYNTH --> ASR
    ASR --> WER
    DIAR --> EXTRACT --> SUMMARY
    EVAL -->|"ground-truth comparison"| EXTRACT
```

## 2. Extraction flowchart

```mermaid
flowchart TD
    A["Speaker-labelled transcript"] --> B["Split into turns"]
    B --> C{"Turn matches<br/>decision pattern?"}
    C -->|"Yes"| D["Record decision"]
    C -->|"No"| E{"Turn matches<br/>action pattern?"}
    E -->|"Yes"| F["Record owner, task, due date"]
    E -->|"No"| G["Discussion — skip"]
    D --> H["Render meeting summary"]
    F --> H
    G --> H
    F --> I{"Due date<br/>recognizable?"}
    I -->|"No (ASR damage)"| J["Flag due date as missing<br/>rather than guess"]
    J --> H
```

## 3. Sequence diagram

```mermaid
sequenceDiagram
    participant M as Meeting Audio
    participant ASR as Transcription + Diarization
    participant X as Extractor
    participant U as Team

    M->>ASR: Recording
    ASR-->>X: Speaker turns (with ASR errors)
    X->>X: Find decisions and action items
    X->>X: Attach owners and due dates
    X-->>U: Summary: decisions + actions
    Note over X,U: Low-confidence items flagged for review
```

## 4. Component map

| Component | File | Responsibility |
|---|---|---|
| Data | `src/meeting_intelligence/data.py` | Synthetic meetings, ground truth |
| ASR | `src/meeting_intelligence/asr.py` | Noise simulation, WER |
| Extraction | `src/meeting_intelligence/extract.py` | Decisions, action items, summary |
| Evaluation | `src/meeting_intelligence/evaluate.py` | Clean vs noised scoring, report |
| CLI | `src/meeting_intelligence/cli.py` | Transcript → summary demo |
| Tests | `tests/test_meeting_intelligence.py` | WER, quality, degradation |

## 5. Production evolution path

```mermaid
flowchart LR
    V1["v1 (this repo)<br/>synthetic meetings<br/>simulated ASR<br/>pattern extraction"]
    V2["v2<br/>AMI corpus audio<br/>faster-whisper + pyannote<br/>DER + WER measured"]
    V3["v3<br/>LLM extraction<br/>calendar/task integration<br/>confidence review UI"]
    V1 --> V2 --> V3
```
