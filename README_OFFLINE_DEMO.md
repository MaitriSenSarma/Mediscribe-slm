# MediScribe – Local Demo Setup

MediScribe is a research prototype for healthcare documentation. It demonstrates:

1. Clinical abbreviation resolution using a context-based rule resolver.
2. Discharge instruction simplification in English and Hindi using a language model and a project QLoRA adapter.
3. Selected automated safety checks and human-review fallback.

This document explains how to prepare the local demo. The GitHub repository does not contain the base model weights or adapter weights.

## Project files

- `demo.py`: Main interactive demo.
- `src/task1_abbreviation.py`: Task 1 rule-based abbreviation resolver.
- `src/task2_safety_checker.py`: Task 2 heuristic safety checks.
- `requirements-demo.txt`: Demo Python dependencies.

## Requirements

Use a compatible Python environment. A GPU is recommended for practical inference, although a CPU test was performed in Colab.

Install a compatible PyTorch build using:
https://pytorch.org/get-started/locally/

Then install the demo dependencies:

```bash
pip install -r requirements-demo.txt
```

## Model files required for Task 2

The demo expects these directories:

```text
models/
├── base/
│   └── Qwen2.5-1.5B-Instruct/
└── task2/
    └── qwen2.5-1.5b-qlora-adapter/
```

You must separately obtain:

1. The Qwen/Qwen2.5-1.5B-Instruct base model from:
   https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
2. The compatible Task 2 QLoRA adapter from the project owner's separately retained training artifacts.

The adapter is not a standalone model. It must be loaded with its compatible base model.

Model weights are not committed to this GitHub repository. Check the applicable model licence before use or redistribution.

## Run the demo

After placing the required model files in the expected directories, open a terminal in the repository folder and run:

```bash
python demo.py
```

The interactive menu offers Task 1 and Task 2. Task 1 uses the rule-based resolver. Task 2 requires the base model and adapter.

## What has been tested

The demo was exercised in a Google Colab CPU environment after separately downloading the Qwen2.5-1.5B-Instruct base model and loading the Task 2 adapter from Google Drive.

An English simplification example produced:

Input:
`Take paracetamol 500 mg by mouth twice daily for 2 days.`

Observed output:
`Take paracetamol 500 mg by mouth twice a day for 2 days.`

The interactive Hindi path returned `HUMAN_REVIEW_REQUIRED` for the demonstrated example. A separate direct Hindi generation test produced an unsafe output and was flagged by the heuristic checker. These results show why human review is necessary.

This test does not establish that a clean installation from this repository works fully offline. The base model and adapter must first be obtained separately, and compatible dependencies must be installed.

## Important limitations

- This is a research prototype, not a clinically approved system.
- Evaluation examples are synthetic, not real patient records.
- Hindi medical simplification remains unreliable.
- Medication details, negations, routes, durations and warnings may be changed or omitted.
- Automated checks are limited heuristics and cannot prove factual or clinical accuracy.
- No independent clinician validation has been completed.
- Every generated clinical instruction must be reviewed by a qualified healthcare professional before any patient use.
