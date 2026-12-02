# MediScribe – Healthcare Documentation Assistant

MediScribe is a research prototype for healthcare documentation. It explores two tasks:

1. Clinical abbreviation resolution.
2. Simplification of discharge instructions in English and Hindi.

The purpose is to make clinical instructions easier to understand while preserving important medical facts. This project is for research and demonstration only. It is not a clinically approved system and must not be used to make patient-care decisions.

## 1. Project Tasks

### Task 1 – Clinical Abbreviation Resolution

This task examines abbreviations commonly found in clinical notes, including OD, BD, TDS, QID, HS, SOS, PRN, PO, IV and IM.

The current live demo uses a context-based rule system:
- It checks the surrounding text.
- It expands an abbreviation when the context supports a clear meaning.
- It returns `REVIEW_REQUIRED` when the context is ambiguous or insufficient.

The Task 1 live demo uses the rule-based resolver in `src/task1_abbreviation.py`. It does not use the 0.5B language model to generate the displayed abbreviation result.

### Task 2 – Discharge Instruction Simplification

This task rewrites discharge instructions into simpler English and Hindi.

The experimental model setup uses:
- Base model: Qwen/Qwen2.5-1.5B-Instruct
- Fine-tuning: 4-bit QLoRA with LoRA adapter
- Adapter: Task 2 QLoRA adapter
- Safety checks: `src/task2_safety_checker.py`

The safety checker looks for selected changes or omissions, such as changed numbers, dose units, route, frequency, duration, negation and emergency warnings. It is a heuristic checker and cannot prove that an output is medically or factually correct.

## 2. Repository Structure

```text
Mediscribe-slm/
├── artifacts/
│   ├── data_quality/
│   ├── task1/
│   ├── task2/
│   └── training/
├── data/
│   ├── task1/
│   ├── task2/
│   └── test_set/
├── demo.py
├── notebooks/
├── reports/
│   ├── live_demo/
│   └── task1_evidence/
├── src/
│   ├── config.py
│   ├── task1_abbreviation.py
│   └── task2_safety_checker.py
├── submission/
│   └── test_sets/
├── DATA_SOURCES.md
├── requirements-demo.txt
├── requirements.txt
└── README.md
```

Model weights, private raw/processed datasets and credentials are not included in this repository.

## 3. Data and Test Sets

The project uses:
- MeDAL, a medical abbreviation disambiguation dataset, for research and abbreviation-resolution preparation.
- A 100-item synthetic Indian abbreviation test set.
- A 100-item synthetic discharge-instruction test set.
- A 25-item synthetic adversarial test set.

The project-specific examples are artificial and do not contain real patient records. Expected outputs and labels were prepared for this project and have not been independently validated by a clinician.

MeDAL is derived from biomedical literature. Its redistribution and reuse conditions must be checked before sharing the dataset or derived text. Raw and processed MeDAL files are excluded from this repository.

See [DATA_SOURCES.md](DATA_SOURCES.md) and [submission/test_sets/labeling_notes.md](submission/test_sets/labeling_notes.md) for details.

## 4. Model and Baseline Configuration

The project contains evidence from different model configurations. They should not be confused:

| Purpose | Configuration |
|---|---|
| Task 1 base-model baseline | Qwen/Qwen2.5-0.5B-Instruct |
| Task 1 live demo | Context-based rule resolver |
| Task 2 base model and adapter | Qwen/Qwen2.5-1.5B-Instruct + QLoRA adapter |
| Task 2 larger comparison baseline | Qwen 7B open instruct model, without project fine-tuning |
| Non-ML comparison | Rule-based approach |

The Task 2 adapter is not a standalone model. It requires its compatible base model.

Model weights and adapter weights are not committed to GitHub. Obtain the model files separately and follow their respective model-card and licence terms.

## 5. Evaluation Summary

### Task 1

On the original 100-item synthetic Indian abbreviation test set:
- Rule-based resolver exact-match accuracy: 93%.
- Answerable-case exact-match accuracy: 100%.
- Human-review recall: 65%.
- Human-review precision: 100%.

On a separate 25-item adversarial test:
- Rule-based accuracy: 56%.
- Human-review precision: approximately 66.67%.
- Human-review recall: approximately 53.33%.

The adversarial evaluation exposed missed review cases and unsafe automatic expansions. The 93% result on the original test set therefore does not establish reliable clinical performance.

The Qwen2.5-0.5B base-model baseline had 0% exact-match accuracy on the 100-item Task 1 test set.

### Task 2

Fair comparison on 86 answerable synthetic examples:

| Baseline | English exact match | Hindi exact match |
|---|---:|---:|
| Qwen2.5-0.5B baseline | 1.16% | 0% |
| Qwen 7B open instruct baseline | 5.81% | 0% |
| Python rule-based baseline | 4.65% | 0% |

The rule-based Hindi baseline abstains rather than performing Hindi translation. These figures measure exact match against project-prepared references, not clinical quality.

The broader project-team review of 200 generated outputs found:
- Factual consistency passed: 42.5%.
- Omission checks passed: 39%.
- Language-quality checks passed: 55%.

These assessments were project-team reviews assisted by ChatGPT, not independent clinician validation. Automated checks are heuristic and may miss errors or raise false alarms.

The fine-tuned adapter showed excessive human-review flagging in the available evaluation. It is experimental and is not recommended for deployment.

Detailed results are available in `artifacts/task1/`, `artifacts/task2/` and `artifacts/training/`.

## 6. Installation

Use a compatible Python environment. A GPU is recommended for practical model inference.

Clone the repository:

```bash
git clone https://github.com/MaitriSenSarma/Mediscribe-slm.git
cd Mediscribe-slm
```

Install a compatible PyTorch build using the official instructions:

https://pytorch.org/get-started/locally/

For the demo dependencies:

```bash
pip install -r requirements-demo.txt
```

For the broader development and evaluation environment:

```bash
pip install -r requirements.txt
```

The exact package versions and hardware compatibility may need adjustment.

## 7. Running the Demo

The interactive demo is started with:

```bash
python demo.py
```

The demo expects the following local model directories:

```text
models/
├── base/
│   └── Qwen2.5-1.5B-Instruct/
└── task2/
    └── qwen2.5-1.5b-qlora-adapter/
```

You must separately obtain the Qwen2.5-1.5B-Instruct base model and place its files in the expected directory. You must also obtain the compatible Task 2 adapter and place it in the adapter directory.

The repository does not include either set of model weights. The demo has been exercised in a Colab CPU environment with separately downloaded base weights and the Drive-stored adapter. This repository alone is therefore not a self-contained offline package.

The Task 1 rule-based resolver can be inspected in `src/task1_abbreviation.py`. Task 2 model inference requires the base model and adapter.

## 8. Live Demo Evidence

The project includes saved evidence files under:

```text
reports/live_demo/
├── cpu_live_demo_evidence.json
└── task1_live_demo_evidence.json
```

These files record selected live tests and observed outputs. A demonstration is not a substitute for clinical validation.

## 9. Limitations and Safety

- This is a research prototype, not a medical device or clinically approved system.
- No real patient records were used in the project test sets.
- Synthetic labels and expected outputs are not independent medical ground truth.
- Hindi simplification and medical translation remain weak and require further evaluation.
- Medication details, negations, routes, durations and warnings may be changed or omitted.
- The safety checker uses limited patterns and cannot detect every hallucination or omission.
- The model may fail to identify cases that require human review.
- The fine-tuned adapter showed excessive review flagging in evaluation.
- No independent clinician validation has been completed.
- No claim of DPDP compliance or clinical safety certification is made.

All generated clinical text must be reviewed by a qualified healthcare professional before any patient use. Do not use this prototype to diagnose, prescribe, change treatment or make urgent-care decisions.

## 10. Responsible Use

Use only synthetic or appropriately authorized data. Do not upload identifiable patient information to this research prototype. Review the model and dataset licences before redistribution or deployment.

## 11. Acknowledgements

- Qwen Team for the Qwen model family.
- Wen, Lu and Reddy for the MeDAL research dataset.
- The maintainers of the open-source libraries used in this project.

This project is an independent student research prototype and is not endorsed by the model or dataset providers.
