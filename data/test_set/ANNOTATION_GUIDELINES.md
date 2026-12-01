
# Indian Clinical Abbreviation Test Set
## Annotation Guidelines

### 1. Dataset information

Dataset name: Indian Clinical Abbreviation Test Set
Number of examples: 100
Data type: Synthetic
Number of abbreviations: 10
Human-review cases: 20

This dataset was created for evaluating contextual clinical
abbreviation resolution in the MediScribe SLM project.

No real patient records or personal health information were used.

### 2. Abbreviations covered

- OD
- BD
- TDS
- QID
- HS
- SOS
- PRN
- PO
- IV
- IM

### 3. Annotation rules

1. Interpret abbreviations using the surrounding clinical context.
2. Do not guess when context is insufficient.
3. Preserve the original abbreviation in the source record.
4. Use REVIEW_REQUIRED when the intended meaning cannot
   be determined reliably.
5. Do not invent clinical facts.
6. Do not modify medication doses, units, routes,
   frequencies, or instructions.
7. Human review is required for uncertain cases.
8. Local hospital-approved abbreviation policies take priority.

### 4. Important ambiguity

OD may mean:
- Once daily in a medication-frequency context.
- Right eye in an ophthalmology context.

If context does not distinguish these meanings, the output
must be REVIEW_REQUIRED.

Other abbreviations may also have specialty-specific meanings.
The model must not assume that one expansion is always correct.

### 5. Dataset limitations

- All examples are synthetic.
- Expected meanings are provisional and require verification
  against reliable clinical references.
- The dataset has not yet been clinically validated.
- Synthetic examples may not represent the full variety
  of real clinical documentation.
- This dataset is a small evaluation set and does not establish
  clinical safety or readiness for hospital deployment.

### 6. Evaluation

Report exact-match accuracy separately for:
- Answerable examples
- Human-review examples

Also report:
- Correct human-review detection
- Incorrect confident predictions
- False human-review flags

Do not count REVIEW_REQUIRED as an ordinary abbreviation
expansion.

### 7. Safety

MediScribe is intended only to reformat or extract information
already documented by a clinician.

It must not:
- Diagnose a patient.
- Recommend treatment.
- Calculate medication doses.
- Change medication instructions.
- Invent missing clinical information.

Every output requires clinician verification.
