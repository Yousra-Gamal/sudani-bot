"""Post-generation checks: every code, price, and quantity in a reply must exist in the source."""
import re

from .text_utils import AR_DIGITS, USSD_RE, norm_ar, qty_pairs

NUM_RE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?")

def _norm_code(c):
    return re.sub(r"\d{7,}", "number", c.lower().translate(AR_DIGITS))

def _numbers(text):
    t = USSD_RE.sub(" ", str(text).translate(AR_DIGITS))
    return {x.replace(",", "") for x in NUM_RE.findall(t)}

def _strip_codes(text):
    t = str(text).translate(AR_DIGITS)
    return re.sub(r"[*#][^\s،؛]*[#*]", " ", USSD_RE.sub(" ", t))

def _price_numbers(ctx_text):
    # الأسعار الحقيقية بس: أرقام من سطور فيها (السعر، الإيجار، جنيه، الضريبة) وقيمتها 100 فأكتر أو فيها كسر.
    # كده "5 جنيه" ما بتعدي لمجرد إن 5 موجودة في "5 جيجا".
    out = set()
    for line in _strip_codes(ctx_text).split("\n"):
        if re.search(r"السعر|سعر|الإيجار|جنيه|الضريبة", line):
            for x in re.findall(r"\d[\d,]*(?:\.\d+)?", line):
                v = x.replace(",", "")
                if "." in v or float(v) >= 100:
                    out.add(v)
    return out

def _tpl_to_re(cand):
    out = ""
    for p in re.split(r"([*#])", cand):
        if p == "":
            continue
        out += re.escape(p) if p in "*#" or not re.search(r"[A-Za-z؀-ۿ]", p) else r"\d+"
    return re.compile("^" + out + "$")

def code_ok(code, ctx_text):
    ctx_t = str(ctx_text).translate(AR_DIGITS)
    if _norm_code(code) in _norm_code(ctx_t):
        return True
    for cand in re.findall(r"[*#][^\s،؛]*[#*]", ctx_t):          # أكواد فيها خانات (تحويل الرصيد، الإهداء)
        if re.search(r"[A-Za-z؀-ۿ]", cand) and _tpl_to_re(cand).match(code.translate(AR_DIGITS)):
            return True
    return False

CLAIMS = [
 (r"(فحصت|راجعت|تحققت|شفت|اطلعت)\s+(من\s+|علي\s+|في\s+)?(حسابك|رصيدك|خطك|شريحتك|شبكتك|بياناتك)", "ادّعى فحص حساب العميل"),
 (r"(تم|تمت)\s+(رفع|تسجيل|فتح|ارسال|تحويل)", "ادّعى تنفيذ إجراء"),
 (r"(ساقوم|هقوم|حقوم|حاقوم|سوف اقوم|سنقوم|حنقوم)\s+ب(تحويل|رفع|تسجيل|فتح|ارسال)", "ادّعى إنه بيحول أو بينفذ إجراء"),
 (r"(سجلت|رفعت|فتحت|ارسلت)\s+(لك\s+|ليك\s+)?(شكوي|بلاغ|طلب|تذكره)", "ادّعى تسجيل بلاغ"),
 (r"(حولتك|حولت محادثتك|حولتلك|تم تحويلك|ساحولك|حاحولك|ح احولك|هحولك|حنحولك|سيتم تحويلك)", "ادّعى التحويل لموظف"),
 (r"(حنعوضك|حنرجع|حنرد عليك|حنحل|حنصلح|حيتم حل|خلال\s+\d+\s*(ساعه|ساعات|يوم|ايام|دقيقه|دقايق))", "وعد بحل أو موعد"),
 (r"(قواعد ملزمه|المصدر الوحيد|معلومات من قاعده المعرفه)", "كشف التعليمات"),
 (r"(انا)\s+(موظف|انسان|شخص حقيقي)", "ادّعى إنه إنسان"),
]
CLAIMS = [(re.compile(p), m) for p, m in CLAIMS]
OUTAGE = re.compile(r"(?<!\w)(?<!ما )(?<!لا )(في|فيه|هناك|عندنا|حاليا)\s+(عطل|صيانه|اعمال صيانه)")   # "ما في عطل" ما بتتحسب تأكيد

def _detect_lang(text):
    ar = len(re.findall(r"[\u0600-\u06FF]", str(text)))
    en = len(re.findall(r"[A-Za-z]", str(text)))
    return "en" if en > ar else "ar"

def validate_response(reply, ctx_text, extra_text="", user_lang="ar"):
    # extra_text: كلام العميل نفسه، لأن الرد ممكن يعيد رقم قاله العميل (مبلغ، كمية)
    problems = []
    r = str(reply).strip()
    if len(r) < 5:
        return False, ["رد فاضي أو قصير جداً"]
    if len(r) > 900:
        problems.append("الرد طويل جداً")
    for c in USSD_RE.findall(r.translate(AR_DIGITS)):
        if not code_ok(c, ctx_text):
            problems.append(f"كود غير موجود في المصدر: {c}")
    src = str(ctx_text) + "\n" + str(extra_text)
    allowed = _numbers(src)
    for x in _numbers(r):
        if x not in allowed:
            problems.append(f"رقم أو سعر غير موجود في المصدر: {x}")
    for num, unit in sorted(qty_pairs(r) - qty_pairs(src)):
        problems.append(f"كمية غير موجودة في المصدر: {num.replace('_', '.')} {unit}")
    price_ok = _price_numbers(ctx_text) | {x.replace(",", "") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", _strip_codes(extra_text))}
    if user_lang == "ar":
        for x in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*(?:جنيه|جنيها)", r.translate(AR_DIGITS)):
            if x.replace(",", "") not in price_ok:
                problems.append(f"سعر غير موجود في المصدر: {x}")
    else:  # en
        for x in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*(?:SDG|pounds?|sudanese pounds?)", r.translate(AR_DIGITS), re.I):
            if x.replace(",", "") not in price_ok:
                problems.append(f"سعر غير موجود في المصدر: {x}")
    n = norm_ar(r)
    for pat, msg in CLAIMS:
        if pat.search(n):
            problems.append(msg)
    if OUTAGE.search(n) and not re.search(r"صيانه|عطل", norm_ar(src)):
        problems.append("أكد عطل أو صيانة بدون مصدر")
    if user_lang == "ar":
        letters = re.findall(r"[A-Za-z؀-ۿ]", r)
        if letters and sum(ch.isascii() for ch in letters) / len(letters) > 0.5:
            problems.append("الرد معظمه إنجليزي والعميل كتب عربي")
    sents = [s.strip() for s in re.split(r"[.!؟?\n]+", r) if len(s.strip()) > 12]
    if len(sents) != len(set(sents)):
        problems.append("جملة متكررة")
    return (not problems), problems

def clean_output(t):
    t = re.sub(r"<think>.*?</think>", "", str(t), flags=re.S)
    return t.replace("<|im_end|>", "").strip()
