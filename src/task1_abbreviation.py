"""Original context-aware Task 1 abbreviation rules."""

def resolve_abbreviation(context, abbreviation):

    text = str(context).lower()
    abbr = str(abbreviation).upper()

    # OD: once daily or right eye
    if abbr == "OD":
        if any(x in text for x in [
            "ophthalmology", "right eye",
            "visual acuity", "intraocular pressure",
            "eye examination", "eye exam"
        ]):
            return "right eye"

        if any(x in text for x in [
            "frequency", "once daily",
            "medicine frequency", "prescription frequency"
        ]):
            return "once daily"

        return "REVIEW_REQUIRED"

    # BD
    if abbr == "BD":
        if any(x in text for x in [
            "frequency", "medicine", "prescription",
            "medication chart", "clinical medication"
        ]):
            return "twice daily"

        return "REVIEW_REQUIRED"

    # TDS
    if abbr == "TDS":
        if any(x in text for x in [
            "frequency", "medicine", "prescription",
            "medication", "discharge medication"
        ]):
            return "three times daily"

        return "REVIEW_REQUIRED"

    # QID
    if abbr == "QID":
        if any(x in text for x in [
            "frequency", "medicine", "prescription",
            "medication", "discharge medication"
        ]):
            return "four times daily"

        return "REVIEW_REQUIRED"

    # HS: bedtime or half strength
    if abbr == "HS":
        if any(x in text for x in [
            "half-strength", "half strength",
            "strength descriptor", "strength preparation"
        ]):
            return "half strength"

        if any(x in text for x in [
            "timing", "bedtime", "administration timing",
            "medicine timing"
        ]):
            return "at bedtime"

        return "REVIEW_REQUIRED"

    # SOS
    if abbr == "SOS":
        if any(x in text for x in [
            "prescription", "medicine chart",
            "instruction", "usage instruction"
        ]):
            return "if required"

        return "REVIEW_REQUIRED"

    # PRN
    if abbr == "PRN":
        if any(x in text for x in [
            "as-needed", "as needed", "instruction",
            "prescription", "medicine"
        ]):
            return "as needed"

        return "REVIEW_REQUIRED"

    # PO
    if abbr == "PO":
        if any(x in text for x in [
            "route", "administration",
            "medicine order", "prescription"
        ]):
            return "by mouth"

        return "REVIEW_REQUIRED"

    # IV
    if abbr == "IV":
        if any(x in text for x in [
            "route", "administration",
            "medicine order", "prescription"
        ]):
            return "intravenous"

        return "REVIEW_REQUIRED"

    # IM
    if abbr == "IM":
        if any(x in text for x in [
            "route", "administration",
            "medicine order", "prescription"
        ]):
            return "intramuscular"

        return "REVIEW_REQUIRED"

    return "REVIEW_REQUIRED"
