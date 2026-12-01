# MediScribe — Task 1: Clinical Abbreviation Resolution

## 1. Objective

Task 1 investigates context-aware resolution of clinical abbreviations.
The system is intended to expand clinician-authored abbreviations where
context supports a clear interpretation and request human review when
the context is missing, ambiguous, or conflicting.

It is not intended to make diagnoses or recommend treatment.

## 2. Data and preparation

The project uses the MeDAL medical abbreviation dataset and a separate
100-case synthetic Indian abbreviation test set.

The Indian test set includes OD, BD, TDS, QID, HS, SOS, PRN, PO, IV,
and IM. It contains 80 answerable cases and 20 cases marked for human
review.

MeDAL was split by abstract ID to reduce leakage across partitions:
- Train: 99,901 examples
- Validation: 10,003 examples
- Test: 9,996 examples
- Observed abstract-ID overlap between splits: zero

The Indian test cases are synthetic and have not undergone clinical
validation. MeDAL provenance and licensing limitations must be
considered before redistribution.

## 3. Baseline experiments

The Qwen2.5-0.5B-Instruct base model was evaluated without fine-tuning
on the 100-case synthetic Indian set:
- Exact-match accuracy: 0%
- Review precision: 0.049
- Review recall: 0.10

A manually authored context-aware rule-based baseline was also
evaluated on that set:
- Overall exact-match accuracy: 93%
- Answerable-case accuracy: 100%
- Review precision: 1.00
- Review recall: 0.65

The rule mappings were developed with knowledge of the synthetic
test cases. Therefore, these results are development-set evidence,
not an unbiased estimate of generalisation.

## 4. Adversarial evaluation

A separate 25-case synthetic adversarial set was created:
- Answerable cases: 10
- Human-review cases: 15
- Overall exact-match accuracy: 56%
- Answerable-case accuracy: 60%
- Review precision: 66.7%
- Review recall: 53.3%
- Review F1: 59.3%

Error analysis identified:
- 7 missed human-review cases, where the rules produced an
  automatic expansion despite the expected review requirement.
- 4 unnecessary human-review cases, where the rules rejected
  answerable examples.

The missed-review cases are particularly important because an
incorrect automatic expansion could be unsafe in a clinical workflow.

## 5. QLoRA training experiment

A QLoRA training run was completed using Qwen2.5-1.5B-Instruct:
- Quantization: 4-bit
- Training examples: 20,000
- Validation examples prepared: 2,000
- Epochs: 1
- Planned optimizer steps: 1,250
- Recorded elapsed time: approximately 186.1 minutes
- Final recorded training loss: approximately 0.6919

The training notebook and run evidence were preserved. However,
the Kaggle runtime reset and the trained adapter weights were not
recovered. The validation loader was prepared, but validation
evaluation was not performed in the saved training loop.

Consequently, fine-tuned model evaluation and comparison are
incomplete. No performance improvement from QLoRA is claimed.

## 6. Limitations and safety

- Synthetic Indian abbreviation cases are not clinician-validated.
- Manually authored rules may overfit the original test examples.
- Adversarial evaluation exposed failures to escalate ambiguous
  or conflicting cases to human review.
- MeDAL licensing and redistribution conditions require verification.
- The fine-tuned adapter is unavailable for evaluation.
- No clinical validation or deployment has been performed.

## 7. Conclusion

The base SLM performed poorly on the synthetic Indian test set.
The rule-based baseline performed better on the original set but
showed substantial weaknesses under adversarial conditions.

The current implementation is a research prototype only.
Ambiguous or conflicting abbreviations must be escalated to a
qualified clinician. The system must not independently determine
clinical meaning or guide patient treatment.

## 8. Reproducibility artifacts

Relevant artifacts are stored in the project:
- data/processed/medal/
- data/test_set/indian_abbreviations_100.csv
- data/task1/test_set/indian_abbreviation_adversarial_25.csv
- artifacts/task1_rule_based_metrics.json
- artifacts/task1_baseline_metrics.json
- artifacts/task1/adversarial_25_metrics.json
- artifacts/task1/adversarial_25_error_analysis.json
- artifacts/task1/task1_final_baseline_comparison.csv
- notebooks/MediScribe_SLM_Development_sanitized.ipynb
- notebooks/MediScribe_Task1_QLoRA_Training.ipynb
