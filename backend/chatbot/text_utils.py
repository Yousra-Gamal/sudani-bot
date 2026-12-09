"""Arabic text normalization, unit/price/code extraction, tokenization, and PII masking."""
import re
import unicodedata

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
USSD_RE = re.compile(r"\*\d[\d*]*[#*]|#\d[\d#*]*#")

def norm_ar(s):
    s = unicodedata.normalize("NFKC", str(s)).translate(AR_DIGITS)
    s = re.sub(r"[ً-ٰٟـ]", "", s)
    s = re.sub(r"[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)        # 11,000 -> 11000
    s = re.sub(r"(?<=\d)\.(?=\d)", "_", s)          # 2.5 -> 2_5 (عشان ما يتخلط مع 5)
    s = re.sub(r"[^\w\s]", " ", s)
    s = re.sub(r"([^\W\d_])\1{2,}", r"\1\1", s)      # تكرار الحروف فقط (مافيييي)، الأرقام ما بتتأثر (1000 تبقى 1000)
    return re.sub(r"\s+", " ", s).strip().lower()

_GB = re.compile(r"(?<!\w)(جيجا|قيقا|غيغا|جيغا|غيقا|جيقا|جيجابايت|قيقابايت|غيغابايت|gb)(?!\w)")
_MB = re.compile(r"(?<!\w)(ميجا|ميقا|ميجابايت|ميقابيت|ميقابايت|ميغا|mb)(?!\w)")

def unify_units(s):
    return _MB.sub("mb", _GB.sub("gb", s))

UNIT_RE = re.compile(r"(\d+(?:_\d+)?)\s*(gb|mb)")

def unit_pairs(text):
    return set(UNIT_RE.findall(unify_units(norm_ar(text))))

def unit_ok(query, doc_text):
    # لو السؤال فيه "700 جيجا" والسجل ما فيه 700 جيجا (مثلاً فيه 700 وحدة)، السجل ده غلط
    q = unit_pairs(query)
    return (not q) or bool(q & unit_pairs(doc_text))

QTY_UNITS = {"gb": "gb", "mb": "mb", "يوم": "day", "ايام": "day", "ساعه": "hour", "ساعات": "hour",
             "دقيقه": "min", "دقايق": "min", "اسبوع": "week", "وحده": "unit", "وحدات": "unit"}
QTY_RE = re.compile(r"(\d+(?:_\d+)?)\s*(gb|mb|يوم|ايام|ساعه|ساعات|دقيقه|دقايق|اسبوع|وحده|وحدات)(?!\w)")

def qty_pairs(text):
    return {(n, QTY_UNITS[u]) for n, u in QTY_RE.findall(unify_units(norm_ar(text)))}

def tokenize(text):
    t = str(text).translate(AR_DIGITS)
    codes = ["u" + re.sub(r"\D+", "_", c).strip("_") for c in USSD_RE.findall(t)]
    return unify_units(norm_ar(t)).split() + codes

def mask_pii(text):
    t = str(text).translate(AR_DIGITS)
    t = re.sub(r"\d{9,}", "[رقم]", t)
    return re.sub(r"\S+@\S+", "[ايميل]", t)
