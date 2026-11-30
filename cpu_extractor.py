import re


# ---------------- Text Normalization ----------------

PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
ENGLISH_DIGITS = "0123456789"

DIGIT_MAP = str.maketrans(
    PERSIAN_DIGITS + ARABIC_DIGITS,
    ENGLISH_DIGITS + ENGLISH_DIGITS,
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

    # Normalize compact Intel names such as Corei3 and COREI5
    text = re.sub(
        r"\b(core)\s*(i[3579])\b",
        r"\1 \2",
        text,
        flags=re.IGNORECASE,
    )

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ---------------- Generation Names ----------------

GENERATION_NAMES = (
    r"اول|یک|دوم|دو|سوم|سه|چهارم|چهار|پنجم|پنج|"
    r"ششم|شش|هفتم|هفت|هشتم|هشت|نهم|نه|دهم|ده|"
    r"یازدهم|یازده|دوازدهم|دوازده|سیزدهم|سیزده|"
    r"چهاردهم|چهارده|پانزدهم|پانزده"
)

GENERATION_VALUE = rf"(?:\d{{1,2}}|{GENERATION_NAMES})"


# ---------------- CPU Regex Patterns ----------------

CPU_PATTERNS = [
    # Intel Core i3/i5/i7/i9 with Persian generation after the family
    r"\b(?:Intel\s+)?(?:Core\s+)?i[3579]\s*نسل\s*(?:اول|دوم|سوم|چهارم|پنجم|ششم|هفتم|هشتم|نهم|دهم|یازدهم|دوازدهم|سیزدهم|چهاردهم|پانزدهم|\d{1,2})\b",

    # Intel Core i3/i5/i7/i9 - Full models
    # Examples: i7-1185G7, i5-1145G7, i5-10300H, i5 8365
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s*[- ]?\s*\d{4,5}(?:[A-Z]\d{1,2}|[A-Z]{1,3})?(?![A-Za-z0-9])",

    # Intel Core i3/i5/i7/i9 - Incomplete models
    # Examples: i5-8, i7-11, i5 12
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s*[- ]\s*\d{1,3}(?![A-Za-z0-9])",

    # Intel Core - Generation only after CPU family
    # Examples: i7 نسل هشتم, Intel Core i5 نسل 12
    rf"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s+نسل\s*{GENERATION_VALUE}(?![A-Za-z0-9])",

    # Intel Core - English generation only
    # Examples: i7 11th Generation, Core i5 12th Gen
    r"(?<![A-Za-z0-9])(?:Intel\s+)?(?:Core\s+)?i[3579]\s+\d{1,2}(?:st|nd|rd|th)\s*(?:generation|gen)(?![A-Za-z0-9])",

    # Intel Core - Generation before CPU family
    # Allows a conjunction, e.g. "نسل ۱۳ و i5"
    rf"نسل\s*{GENERATION_VALUE}\s*(?:و\s*)?(?:Intel\s+)?(?:Core\s+)?i[3579](?![A-Za-z0-9])",
    r"\d{1,2}(?:st|nd|rd|th)\s*(?:generation|gen)\s*(?:and\s*)?(?:Intel\s+)?(?:Core\s+)?i[3579](?![A-Za-z0-9])",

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

    model = re.sub(r"\bintel\s+", "Intel ", model, flags=re.IGNORECASE)
    model = re.sub(r"\bamd\s+", "AMD ", model, flags=re.IGNORECASE)
    model = re.sub(r"\bcore\s+", "Core ", model, flags=re.IGNORECASE)
    model = re.sub(r"\bryzen\s+", "Ryzen ", model, flags=re.IGNORECASE)

    # Reorder generation-first mentions into a consistent CPU-family format.
    generation_first = re.fullmatch(
        r"نسل\s*(\d{1,2})\s*و\s*(?:Intel\s+)?(?:Core\s+)?(i[3579])",
        model,
        flags=re.IGNORECASE,
    )
    if generation_first:
        family = generation_first.group(2).lower()
        model = f"{family} نسل {generation_first.group(1)}"

    model = re.sub(r"\s+", " ", model)

    return model


# ---------------- CPU Extraction ----------------

def extract_cpu_models(title, description):
    text = normalize_text(f"{title or ''} {description or ''}")

    #print("CPU EXTRACTOR INPUT:", text)
    #print("CPU EXTRACTOR RESULT:", [p.findall(text) for p in COMPILED_PATTERNS])

    if not text:
        return []

    found_models = []

    for pattern in COMPILED_PATTERNS:
        for match in pattern.finditer(text):
            model = normalize_cpu_model(match.group(0))

            # Different patterns may capture overlapping parts of the same
            # CPU mention. Keep the more complete capture in that case.
            overlapping_index = next(
                (
                    index
                    for index, existing in enumerate(found_models)
                    if model in existing or existing in model
                ),
                None,
            )

            if overlapping_index is None:
                found_models.append(model)
            elif len(model) > len(found_models[overlapping_index]):
                found_models[overlapping_index] = model

    return found_models
