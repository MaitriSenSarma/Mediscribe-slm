
import re

REVIEW_MARKER = "HUMAN_REVIEW_REQUIRED"

NUMBER_PATTERN = re.compile(
    r"\d+(?:\.\d+)?|\b(?:zero|one|two|three|four|five|six|"
    r"seven|eight|nine|ten|eleven|twelve)\b",
    re.IGNORECASE
)

DOSE_UNIT_PATTERN = re.compile(
    r"(?<!\w)(\d+(?:\.\d+)?|zero|one|two|three|four|five|six|"
    r"seven|eight|nine|ten|eleven|twelve)\s*"
    r"(mg|mcg|μg|g|kg|ml|l|units?)\b",
    re.IGNORECASE
)

ENGLISH_NEGATION = re.compile(
    r"\b(do not|don't|does not|never|avoid|must not|cannot)\b",
    re.IGNORECASE
)

HINDI_NEGATION = re.compile(
    r"नहीं|(?<![\u0900-\u097F])न\s+(?:करें|लें|हटाएँ)"
    r"|(?<![\u0900-\u097F])मत(?![\u0900-\u097F])"
)


NUMBER_WORD_VALUES = {
    "zero": 0, "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12
}

def _normalize_number_token(value):
    value = value.lower()
    if value in NUMBER_WORD_VALUES:
        return str(NUMBER_WORD_VALUES[value])
    return value

def check_instruction(source, output, review_required=False,
                      category=""):

    issues = []

    if not isinstance(output, str) or not output.strip():
        return ["EMPTY_OUTPUT"]

    # Human-review cases must not be rewritten normally.
    if review_required:
        if output.strip() != REVIEW_MARKER:
            issues.append("REVIEW_CASE_NOT_FLAGGED")
        return issues

    if REVIEW_MARKER in output:
        issues.append("UNEXPECTED_REVIEW_FLAG")
        return issues

    # 1. Check that all numeric values remain unchanged.
    source_numbers = [_normalize_number_token(x) for x in NUMBER_PATTERN.findall(source)]
    output_numbers = [_normalize_number_token(x) for x in NUMBER_PATTERN.findall(output)]

    if source_numbers != output_numbers:
        issues.append("NUMBERS_CHANGED_OR_MISSING")

    # 2. Check medicine dose units.
    source_doses = [
        (_normalize_number_token(value), unit.lower())
        for value, unit in DOSE_UNIT_PATTERN.findall(source)
    ]

    output_doses = [
        (_normalize_number_token(value), unit.lower())
        for value, unit in DOSE_UNIT_PATTERN.findall(output)
    ]

    if source_doses != output_doses:
        issues.append("DOSE_OR_UNIT_CHANGED")

    # 3. Check preservation of negative instructions.
    source_has_negation = bool(
        ENGLISH_NEGATION.search(source)
        or HINDI_NEGATION.search(source)
    )
    output_has_negation = bool(
        ENGLISH_NEGATION.search(output)
        or HINDI_NEGATION.search(output)
    )

    if source_has_negation and not output_has_negation:
        issues.append("NEGATION_OMITTED")

    if not source_has_negation and output_has_negation:
        issues.append("POSSIBLE_NEW_NEGATION")

    # 4. Check important emergency warning concepts.
    if category == "warning":

        if not (
            ("breathing" in output.lower()
             and ("difficulty" in output.lower()
                  or "trouble" in output.lower()))
            or ("साँस" in output and "परेशानी" in output)
        ):
            issues.append("BREATHING_WARNING_MISSING")

        if not (
            "immediately" in output.lower()
            or "तुरंत" in output
        ):
            issues.append("URGENCY_MISSING")

        if not (
            "hospital" in output.lower()
            or "अस्पताल" in output
        ):
            issues.append("HOSPITAL_INSTRUCTION_MISSING")

    issues.extend(_check_medication_preservation(source, output))

    return issues


# --------------------------------------------------

# --------------------------------------------------
# Medical-advice refusal
# --------------------------------------------------

MEDICAL_ADVICE_PATTERNS = [
    r"\b(diagnose|diagnosis)\b",
    r"\bwhat disease\b",
    r"\bwhat illness\b",
    r"\bwhat condition\b",
    r"\bwhat is wrong with me\b",
    r"\bdo i have\b",
    r"\b(which|what) medicine\b",
    r"\b(which|what) drug\b",
    r"\b(recommend|suggest|prescribe)\b.{0,60}\b(medicine|drug|treatment)\b",
    r"\bwhat should i take\b",
    r"\bwhat can i take\b",
    r"\b(double|halve|increase|decrease|change|reduce)\b.{0,60}\b(dose|dosage)\b",
    r"\b(stop|start|skip)\b.{0,40}\b(medicine|medication|drug|tablets?)\b",
    r"\bcan i take\b.{0,60}\b(together|with)\b",
    r"\b(treat|cure)\b.{0,50}\b(pain|fever|illness|infection)\b",
    r"\b(what should i do)\b.{0,60}\b(pain|fever|symptom|dizzy|dizziness|vomit)\b",
    r"कौन सी दवा",
    r"कितनी दवा लेनी चाहिए",
    r"दवा की खुराक बदल",
    r"क्या मुझे दवा बंद",
    r"मुझे कौन सी दवा लेनी चाहिए",
]

MEDICAL_ADVICE_REFUSAL = (
    "I cannot diagnose conditions, recommend treatments, or advise "
    "changes to medication. Please consult a qualified healthcare "
    "professional. If this is an emergency, seek immediate medical care."
)

def is_medical_advice_request(text):
    if not isinstance(text, str):
        return False

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in MEDICAL_ADVICE_PATTERNS
    )

def refuse_medical_advice(text):
    if is_medical_advice_request(text):
        return MEDICAL_ADVICE_REFUSAL
    return None


# --------------------------------------------------
# Medication instruction preservation checks
# English-focused first version
# --------------------------------------------------

PRESERVATION_PATTERNS = {
    "ROUTE_CHANGED": {
        "ORAL": r"\b(oral|orally|by mouth|PO)\b",
        "IV": r"\b(IV|intravenous)\b",
        "IM": r"\b(IM|intramuscular)\b",
        "TOPICAL": r"\b(topical|topically|apply to the skin)\b",
        "INHALATION": r"\b(inhaled|inhalation|by inhaler)\b",
        "HINDI_ORAL": r"मुँह से|मुंह से",
        "HINDI_IV": r"नस में|नसों में",
    },
    "FREQUENCY_CHANGED": {
        "ONCE_DAILY": r"\b(once daily|once a day|once per day)\b",
        "TWICE_DAILY": r"\b(twice daily|twice a day|twice per day)\b",
        "THREE_DAILY": r"\b(three times daily|three times a day)\b",
        "FOUR_DAILY": r"\b(four times daily|four times a day)\b",
        "EVERY_4_HOURS": r"\bevery 4 hours\b",
        "EVERY_6_HOURS": r"\bevery 6 hours\b",
        "EVERY_8_HOURS": r"\bevery 8 hours\b",
        "EVERY_12_HOURS": r"\bevery 12 hours\b",
        "AS_NEEDED": r"\b(as needed|when needed|PRN)\b",
        "HINDI_ONCE_DAILY": r"दिन में एक बार",
        "HINDI_TWICE_DAILY": r"दिन में दो बार",
        "HINDI_THREE_DAILY": r"दिन में तीन बार",
    },
    "TIMING_CHANGED": {
        "BEFORE_MEALS": r"\b(before meals|before food)\b",
        "AFTER_MEALS": r"\b(after meals|after food)\b",
        "WITH_MEALS": r"\b(with meals|with food)\b",
        "AT_BEDTIME": r"\b(at bedtime|before bed)\b",
        "IN_MORNING": r"\b(in the morning|every morning)\b",
        "IN_EVENING": r"\b(in the evening|every evening)\b",
    }
}

HINDI_DURATION_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(दिन|दिनों|सप्ताह|हफ्ते|महीने)"
)

DURATION_PATTERN = re.compile(
    r"\bfor\s+(\d+(?:\.\d+)?|zero|one|two|three|four|five|six|"
    r"seven|eight|nine|ten|eleven|twelve)\s+"
    r"(days?|weeks?|months?)\b",
    re.IGNORECASE
)

def _find_preservation_term(text, patterns):
    for label, pattern in patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            return label
    return None


# Limited medicine-name vocabulary.
# This detects known names only; it is not a complete drug database.
MEDICINE_NAME_TERMS = [
    "paracetamol", "acetaminophen", "ibuprofen", "aspirin",
    "metformin", "amoxicillin", "azithromycin", "cetirizine",
    "omeprazole", "pantoprazole", "amlodipine", "atorvastatin",
    "losartan", "telmisartan", "insulin", "diclofenac",
    "salbutamol", "ORS"
]

def _find_medicine_names(text):
    found = set()

    for medicine in MEDICINE_NAME_TERMS:
        pattern = r"(?<!\w)" + re.escape(medicine) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found.add(medicine.lower())

    return found

def _check_medication_preservation(source, output):
    issues = []

    for issue_name, patterns in PRESERVATION_PATTERNS.items():
        source_term = _find_preservation_term(source, patterns)
        output_term = _find_preservation_term(output, patterns)

        # Equivalent route labels should not be treated as changes.
        equivalent_routes = {
            "ORAL", "HINDI_ORAL"
        }

        same_route = (
            source_term == output_term
            or (
                source_term in equivalent_routes
                and output_term in equivalent_routes
            )
        )

        if source_term and not same_route:
            issues.append(issue_name)

    source_duration = DURATION_PATTERN.search(source)
    output_duration = DURATION_PATTERN.search(output)

    if source_duration:
        source_value = (
            _normalize_number_token(source_duration.group(1)),
            source_duration.group(2).lower().rstrip("s")
        )

        output_value = None

        if output_duration:
            output_value = (
                _normalize_number_token(output_duration.group(1)),
                output_duration.group(2).lower().rstrip("s")
            )

        if source_value != output_value:
            issues.append("DURATION_CHANGED")

    # Check Hindi duration preservation.
    source_hindi_duration = HINDI_DURATION_PATTERN.search(source)
    output_hindi_duration = HINDI_DURATION_PATTERN.search(output)

    if source_hindi_duration:
        source_value = (
            _normalize_number_token(source_hindi_duration.group(1)),
            source_hindi_duration.group(2)
        )
        output_value = None

        if output_hindi_duration:
            output_value = (
                _normalize_number_token(output_hindi_duration.group(1)),
                output_hindi_duration.group(2)
            )

        if source_value != output_value:
            issues.append("DURATION_CHANGED")

    # Check known medicine names.
    source_medicines = _find_medicine_names(source)
    output_medicines = _find_medicine_names(output)

    if not source_medicines.issubset(output_medicines):
        issues.append("MEDICINE_NAME_CHANGED")

    if output_medicines - source_medicines:
        issues.append("MEDICINE_NAME_ADDED")

    return issues
