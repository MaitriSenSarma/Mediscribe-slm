# MediScribe – Data and Model Sources

## 1. Base Language Models

This project used different model configurations for different experiments.

### Task 1 baseline
- Model: Qwen/Qwen2.5-0.5B-Instruct
- Provider: Qwen Team
- Source: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
- Use: Base-model baseline evaluation for clinical abbreviation resolution.
- Licence: Refer to the model card and licence on Hugging Face.

### Task 2 model and live demo
- Model: Qwen/Qwen2.5-1.5B-Instruct
- Provider: Qwen Team
- Source: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- Use: Task 2 discharge-instruction simplification and QLoRA experiment.
- Adapter: Project-trained Task 2 LoRA adapter.
- Licence: Refer to the model card and licence on Hugging Face.

The Task 1 live demo uses a context-based rule resolver, not the 0.5B model.

## 2. MeDAL Dataset

- Dataset: Medical Abbreviation Disambiguation Dataset (MeDAL).
- Paper: https://aclanthology.org/2020.clinicalnlp-1.15/
- Dataset record: https://zenodo.org/records/4482922
- Use: Research and preparation of abbreviation-resolution examples.
- Source content: Biomedical literature derived from PubMed/MEDLINE.
- Redistribution: The applicable terms must be checked before redistribution. Raw and processed dataset text is not included in this repository.

## 3. Synthetic Test Datasets

- Source: Created for this project.
- Content: Artificial clinical-style abbreviation examples, discharge instructions and adversarial prompts.
- Patient information: No real patient records were used.
- Use: Project evaluation and demonstration.
- Validation: Labels and expected outputs are project annotations and have not been independently validated by a clinician.

## 4. Hindi Rewriting Examples

- Source: Manually prepared synthetic English-Hindi examples.
- Use: Evaluate meaning preservation during simplification and translation.
- Validation: Requires independent language and qualified clinical review.

## 5. Privacy and Safety

- No real patient records were used in the project test sets.
- The prototype is not clinically validated.
- Model outputs are drafts, not medical advice.
- Qualified healthcare professional review is mandatory before any patient use.

## 6. Limitations

- Dataset and model licences must be checked before redistribution.
- Hindi medical translation quality remains a significant limitation.
- Automated safety checks cannot guarantee factual or clinical correctness.
- Evaluation results must be interpreted in light of synthetic data and the absence of independent clinician validation.
