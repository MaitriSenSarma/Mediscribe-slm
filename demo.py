
"""MediScribe healthcare documentation assistant.

Task 1: Clinical abbreviation resolution.
Task 2: Discharge instruction simplification.

All generated clinical text is a draft and requires
qualified healthcare professional review.
"""

import re
import torch
import pandas as pd

from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

from src.task1_abbreviation import resolve_abbreviation
from src.task2_safety_checker import (
    check_instruction,
    is_medical_advice_request,
    refuse_medical_advice
)

PROJECT = Path(__file__).resolve().parent

BASE_MODEL = PROJECT / "models/base/Qwen2.5-1.5B-Instruct"
ADAPTER = PROJECT / "models/task2/qwen2.5-1.5b-qlora-adapter"

SUPPORTED_ABBREVIATIONS = [
    "TDS", "QID", "SOS", "PRN", "BD",
    "OD", "HS", "PO", "IV", "IM"
]

tokenizer = None
model = None


def load_model():
    """Load the local base model and saved adapter once."""
    global tokenizer, model

    if model is not None:
        return

    print("\nLoading MediScribe model on CPU...")
    print("This may take a few minutes the first time.")

    tokenizer = AutoTokenizer.from_pretrained(
        str(BASE_MODEL),
        local_files_only=True
    )

    base_model = AutoModelForCausalLM.from_pretrained(
        str(BASE_MODEL),
        torch_dtype="auto",
        low_cpu_mem_usage=True,
        local_files_only=True
    )

    model = PeftModel.from_pretrained(
        base_model,
        str(ADAPTER),
        is_trainable=False,
        local_files_only=True
    )

    model.eval()
    print("Model and adapter loaded successfully.")


def task1():
    print("\n========== TASK 1 ==========")
    print("CLINICAL ABBREVIATION RESOLUTION")

    sentence = input("\nEnter a clinical sentence: ").strip()

    if not sentence:
        print("Please enter a sentence.")
        return

    found = [
        abbr for abbr in SUPPORTED_ABBREVIATIONS
        if re.search(
            r"\b" + re.escape(abbr) + r"\b",
            sentence,
            re.IGNORECASE
        )
    ]

    if not found:
        print("No supported abbreviation detected.")
        print("Supported:", ", ".join(SUPPORTED_ABBREVIATIONS))
        return

    if len(found) == 1:
        abbreviation = found[0]
    else:
        print("Detected:", ", ".join(found))
        abbreviation = input(
            "Which abbreviation do you want to resolve? "
        ).strip().upper()

        if abbreviation not in found:
            print("Invalid selection.")
            return

    result = resolve_abbreviation(sentence, abbreviation)

    print("\nOriginal sentence:", sentence)
    print("Abbreviation:", abbreviation)
    print("Expansion:", result)

    if result == "REVIEW_REQUIRED":
        print("Decision: HUMAN REVIEW REQUIRED")
    else:
        print("Decision: Rule-based expansion")

    print("This interpretation is not clinically validated.")


def generate_simplification(source, language):
    """Generate one-language simplification using the local model."""

    system_prompt = """
You are MediScribe, a healthcare documentation simplification assistant.

Rewrite only the supplied clinician-authored discharge instruction
in simpler language in the requested language.

Do not diagnose, prescribe, recommend, or add medical advice.

Preserve every medicine name, number, dose, unit, route,
frequency, duration, timing, warning, condition, and negation.
Do not remove any instruction or change its meaning.
Do not invent missing information.

If any part is unclear or cannot be safely simplified,
return exactly HUMAN_REVIEW_REQUIRED.

Return only the simplified instruction.
Do not return JSON, labels, or explanations.
"""

    user_prompt = (
        "Requested language: " + language +
        "\nOriginal discharge instruction:\n" + source +
        "\nSimplify this instruction without changing any facts."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    with torch.inference_mode():
        output = model.generate(
            **inputs,
            max_new_tokens=180,
            do_sample=False,
            repetition_penalty=1.05,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id
        )

    new_tokens = output[0][inputs["input_ids"].shape[1]:]

    result = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True
    ).strip()

    # Some outputs may follow the JSON format used during training.
    try:
        import json
        parsed = json.loads(result)

        if isinstance(parsed, dict):
            key = "english" if language == "English" else "hindi"
            if key in parsed:
                result = str(parsed[key]).strip()
    except (ValueError, TypeError):
        pass

    return result


def task2():
    print("\n========== TASK 2 ==========")
    print("DISCHARGE INSTRUCTION SIMPLIFICATION")

    source = input(
        "\nEnter the original discharge instruction:\n"
    ).strip()

    if not source:
        print("Please enter an instruction.")
        return

    # Refuse requests for medical advice.
    refusal = refuse_medical_advice(source)

    if refusal:
        print("\nREQUEST NOT ACCEPTED")
        print(refusal)
        print("Please consult a qualified healthcare professional.")
        return

    print("\nChoose output language:")
    print("1. English")
    print("2. Hindi")

    choice = input("\nEnter 1 or 2: ").strip()

    if choice == "1":
        language = "English"
    elif choice == "2":
        language = "Hindi"
    else:
        print("Invalid choice.")
        return

    try:
        load_model()

        print("\nGenerating simplified", language, "instruction...")
        print("Please wait. CPU generation may take a few minutes.")

        generated = generate_simplification(source, language)

    except Exception as error:
        print("\nGENERATION FAILED")
        print("Error:", str(error))
        print("No simplified instruction was generated.")
        print("HUMAN REVIEW REQUIRED")
        return

    print("\n========== RESULT ==========")
    print("Original instruction:")
    print(source)

    print("\nSimplified", language, "draft:")
    print(generated)

    if not generated or "HUMAN_REVIEW_REQUIRED" in generated:
        print("\nSAFETY STATUS: HUMAN REVIEW REQUIRED")
        print("The model could not provide a usable simplification.")
        return

    print("\n========== SAFETY STATUS ==========")

    if language == "English":
        issues = check_instruction(
            source=source,
            output=generated,
            review_required=False,
            category=""
        )

        if issues:
            print("HUMAN REVIEW REQUIRED")
            print("The following checks raised concerns:")
            for issue in issues:
                print("-", issue)
        else:
            print("No issue detected by the implemented checks.")
            print("This does NOT prove factual or clinical accuracy.")
            print("Qualified professional review is still required.")

    else:
        print("HUMAN REVIEW REQUIRED")
        print("Hindi semantic safety checking is incomplete.")

    print("\nIMPORTANT:")
    print("This is an AI-generated draft, not an approved clinical instruction.")
    print("A qualified healthcare professional must verify it before use.")


def main():
    while True:
        print("\n" + "=" * 58)
        print("                 MEDISCRIBE")
        print("       Healthcare Documentation Assistant")
        print("=" * 58)

        print("1. Task 1 - Clinical Abbreviation Resolution")
        print("2. Task 2 - Discharge Instruction Simplification")
        print("0. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            task1()
        elif choice == "2":
            task2()
        elif choice == "0":
            print("MediScribe demo closed.")
            break
        else:
            print("Invalid choice. Enter 1, 2 or 0.")


if __name__ == "__main__":
    main()
