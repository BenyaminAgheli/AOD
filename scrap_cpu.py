import json
import re
from datetime import datetime
from pathlib import Path


# ---------------- Configuration ----------------

TODAY = datetime.now().strftime("%Y-%m-%d")

INPUT_DIR = Path("details")
OUTPUT_DIR = Path("cpu_models")

INPUT_FILE = INPUT_DIR / f"{TODAY}.json"
OUTPUT_FILE = OUTPUT_DIR / f"{TODAY}.json"

# -1 = All ads
ADS_LIMIT = 20


# ---------------- Text Normalization ----------------

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"

DIGIT_MAP = str.maketrans(
    PERSIAN_DIGITS + ARABIC_DIGITS,
    ENGLISH_DIGITS + ENGLISH_DIGITS
)


def normalize_text(text):
    if not text:
        return ""

    text = text.translate(DIGIT_MAP)

    # Normalize Arabic and Persian characters
    text = text.replace("ي", "ی")
    text = text.replace("ك", "ک")

    # Normalize zero-width and non-standard spaces
    text = text.replace("\u200c", " ")
    text = text.replace("\u200f", "")
    text = text.replace("\u200e", "")
    text = text.replace("\xa0", " ")

    # Normalize dash characters
    text = re.sub(r"[–—−]", "-", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()

# ---------------- Generation Names ----------------

GENERATION_NAMES = (
    r"اول|دوم|سوم|چهارم|پنجم|ششم|هفتم|هشتم|نهم|"
    r"دهم|یازدهم|دوازدهم|سیزدهم|چهاردهم|پانزدهم"
)

GENERATION_VALUE = rf"(?:\d{{1,2}}|{GENERATION_NAMES})"

# Examples:
# نسل 11
# نسل یازدهم
# 11th Generation
# 11th Gen
GENERATION_PATTERNS = [
    rf"نسل\s*{GENERATION_VALUE}",
    r"\d{1,2}(?:st|nd|rd|th)\s*(?:generation|gen)",
    r"(?:generation|gen)\s*\d{1,2}",
]


# ---------------- CPU Regex Patterns ----------------

CPU_PATTERNS = [
    r"\bi[3579]\s*نسل\s*(?:اول|دوم|سوم|چهارم|پنجم|ششم|هفتم|هشتم|نهم|دهم|یازدهم|دوازدهم|سیزدهم|چهاردهم|پانزدهم|\d{1,2})\b",
    r"\b(?:Core\s+)?i[3579]\s*نسل\s*(?:اول|دوم|سوم|چهارم|پنجم|ششم|هفتم|هشتم|نهم|دهم|یازدهم|دوازدهم|سیزدهم|چهاردهم|پانزدهم|\d{1,2})\b",

    # Intel Core i3/i5/i7/i9 - Full models
    # Examples: i7-1185G7, i5-1145G7, i5-10300H
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s*[- ]?\s*\d{4,5}(?:[A-Z]\d{1,2}|[A-Z]{1,3})?(?![A-Za-z0-9])",

    # Intel Core i3/i5/i7/i9 - Incomplete models
    # Examples: i5-8, i7-11, i5 12
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s*[- ]\s*\d{1,3}(?![A-Za-z0-9])",

    # Intel Core i3/i5/i7/i9 - Generation only
    # Examples: i7 نسل هشتم, Intel Core i5 نسل 12
    rf"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s+نسل\s*{GENERATION_VALUE}(?![A-Za-z0-9])",

    # Intel Core - English generation only
    # Examples: i7 11th Generation, Core i5 12th Gen
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s+\d{1,2}(?:st|nd|rd|th)\s*(?:generation|gen)(?![A-Za-z0-9])",

    # Intel Core - Generation before CPU family
    # Examples: نسل هشتم Core i7, 11th Generation Intel Core i5
    rf"نسل\s*{GENERATION_VALUE}\s*(?:Intel\s+)?(?:Core\s+)?i[3579](?![A-Za-z0-9])",
    r"\d{1,2}(?:st|nd|rd|th)\s*(?:generation|gen)\s*(?:Intel\s+)?(?:Core\s+)?i[3579](?![A-Za-z0-9])",

    # Intel Core Ultra
    r"(?<![A-Za-z0-9])(?:Intel\s+)?Core\s+Ultra\s+[3579]\s*[- ]?\s*\d{3,5}(?:[A-Z]\d{1,2}|[A-Z]{1,3})?(?![A-Za-z0-9])",

    # Intel Core new naming
    r"(?<![A-Za-z0-9])(?:Intel\s+)?Core\s+[3579]\s*[- ]?\s*\d{3,5}[A-Z]{0,3}(?![A-Za-z0-9])",

    # Intel Pentium
    r"(?<![A-Za-z0-9])(?:Intel\s+)?Pentium\s+[A-Z]?\s*\d{3,5}[A-Z]{0,3}(?![A-Za-z0-9])",

    # Intel Celeron
    r"(?<![A-Za-z0-9])(?:Intel\s+)?Celeron\s+[A-Z]?\s*\d{3,5}[A-Z]{0,3}(?![A-Za-z0-9])",

    # Intel N-series
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Processor\s+)?N\d{3,4}(?![A-Za-z0-9])",

    # AMD Ryzen AI
    r"(?<![A-Za-z0-9])(?:AMD\s+)?Ryzen\s+AI\s+[3579]\s*[- ]?\s*\d{3,5}(?:[A-Z]\d{1,2}|[A-Z]{1,3})?(?![A-Za-z0-9])",

    # AMD Ryzen full models
    # Examples: Ryzen 5 3500U, Ryzen 7 7435HS
    r"(?<![A-Za-z0-9])(?:AMD\s+)?Ryzen\s+[3579]\s*[- ]?\s*\d{4,5}(?:[A-Z]\d{1,2}|[A-Z]{1,3})?(?![A-Za-z0-9])",

    # AMD Ryzen incomplete models
    r"(?<![A-Za-z0-9])(?:AMD\s+)?Ryzen\s+[3579]\s*[- ]\s*\d{1,3}(?![A-Za-z0-9])",

    # AMD Athlon
    r"(?<![A-Za-z0-9])(?:AMD\s+)?Athlon\s+[A-Z]?\s*\d{3,5}[A-Z]{0,3}(?![A-Za-z0-9])",

    # AMD A-series
    r"(?<![A-Za-z0-9])(?:AMD\s+)?A[468]\s*[- ]?\s*\d{3,5}[A-Z]{0,3}(?![A-Za-z0-9])",

    # Intel Xeon
    r"(?<![A-Za-z0-9])(?:Intel\s+)?Xeon\s+[A-Z0-9-]{3,20}(?![A-Za-z0-9])",
]


COMPILED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in CPU_PATTERNS
]


# ---------------- CPU Model Normalization ----------------

def normalize_cpu_model(model):
    model = re.sub(r"\s+", " ", model.strip())
    model = re.sub(r"\s*-\s*", "-", model)

    model = re.sub(
        r"\bintel\s+",
        "Intel ",
        model,
        flags=re.IGNORECASE
    )

    model = re.sub(
        r"\bamd\s+",
        "AMD ",
        model,
        flags=re.IGNORECASE
    )

    model = re.sub(
        r"\bcore\s+",
        "Core ",
        model,
        flags=re.IGNORECASE
    )

    model = re.sub(
        r"\bryzen\s+",
        "Ryzen ",
        model,
        flags=re.IGNORECASE
    )

    return model


# ---------------- CPU Extraction ----------------

def extract_cpu_models(title, description):
    text = normalize_text(f"{title or ''} {description or ''}")

    if not text:
        return []

    found_models = []

    for pattern in COMPILED_PATTERNS:
        for match in pattern.finditer(text):
            model = normalize_cpu_model(match.group(0))

            if model not in found_models:
                found_models.append(model)

    return found_models


# ---------------- File Handling ----------------

def load_ads():
    if not INPUT_FILE.exists():
        print(f"Input file not found: {INPUT_FILE}")
        return []

    try:
        with INPUT_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print("Invalid input format. Expected a JSON list.")
            return []

        return data

    except (json.JSONDecodeError, OSError) as error:
        print(f"Could not read input file: {error}")
        return []


def save_results(results):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    temp_file = OUTPUT_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=4)

    temp_file.replace(OUTPUT_FILE)


# ---------------- Main ----------------

def main():
    ads = load_ads()

    if not ads:
        print("No ads found.")
        return

    if ADS_LIMIT != -1:
        ads = ads[:ADS_LIMIT]

    results = []

    print(f"Total ads to process: {len(ads)}")

    for index, ad in enumerate(ads, start=1):
        title = ad.get("title") or ""
        description = ad.get("description") or ""

        cpu_models = extract_cpu_models(title, description)

        result = {
            "url": ad.get("url"),
            "title": title,
            "cpu_models": cpu_models,
            "cpu_model": cpu_models[0] if cpu_models else None,
        }

        results.append(result)
        save_results(results)

        print(
            f"[{index}/{len(ads)}] "
            f"CPU: {result['cpu_model'] or 'Not found'}"
        )

    print(f"\nResults saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
