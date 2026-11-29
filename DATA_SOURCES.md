
# MediScribe SLM – Data and Model Sources

## 1. Base Language Model

- Model: Qwen2.5-0.5B-Instruct
- Provider: Qwen Team
- Source: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
- Intended use: Medical abbreviation resolution and discharge instruction simplification.
- License: Verify the model card and license before distribution.

## 2. MeDAL Dataset

- Dataset: Medical Abbreviation Disambiguation Dataset.
- Source: https://github.com/BruceWen120/MeDAL
- Intended use: Research and preparation of abbreviation-resolution examples.
- License: Verify the exact dataset license before use or redistribution.

## 3. Synthetic Test Dataset

- Source: Created for this project.
- Content: Artificial clinical-style examples and discharge instructions.
- Patient information: No real patient records.
- Intended use: Independent model evaluation.

## 4. Hindi Rewriting Examples

- Source: Manually prepared synthetic English-Hindi examples.
- Intended use: Evaluate clinical meaning preservation during simplification and translation.
- Validation: Requires qualified human review.

## 5. Privacy and Safety

- No real patient records are used.
- No personally identifiable patient information is collected.
- Model outputs are drafts, not medical advice.
- Clinician review is mandatory before patient use.

## 6. Limitations

- The model is not clinically validated.
- Hindi medical translation quality requires independent evaluation.
- Dataset licenses must be checked before redistribution.
- All evaluation results must be reported honestly.
