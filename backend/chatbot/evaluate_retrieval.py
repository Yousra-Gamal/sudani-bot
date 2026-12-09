"""Retrieval evaluation and RERANK_MIN calibration. Run: python -m chatbot.evaluate_retrieval"""
import os
import re

import numpy as np
import pandas as pd

from .config import AUTO_CALIBRATE, DEFAULT_COMPANY, EVAL_RETRIEVAL_PATH, RERANK_MIN
from .retrieval import retrieve, select_context
from .text_utils import norm_ar, unit_ok

if os.path.exists(EVAL_RETRIEVAL_PATH):
    EV = pd.read_csv(EVAL_RETRIEVAL_PATH, encoding="utf-8-sig").fillna("")
else:
    print("ما لقيت ملف التقييم، بستخدم أسئلة قليلة جداً. ارفعي eval_retrieval.csv.")
    EV = pd.DataFrame([("سعر باقة 5 جيجا الاسبوعية كم؟", "5 جيجا أسبوعية"), ("كود الرصيد", "كود معرفة الرصيد"),
                       ("ما هو احسن مطعم في الخرطوم", "")], columns=["question", "expected"])

def _match(title, expected):
    t = norm_ar(title)
    for e in str(expected).split("|"):
        e = norm_ar(e.strip())
        if e and re.search(rf"(?<!\w){re.escape(e)}(?!\w)", t):
            return True
    return False

rows = []
for q, exp in zip(EV.question, EV.expected):
    hits = retrieve(q, DEFAULT_COMPANY)
    flt = [h for h in hits if unit_ok(q, h["text"])]
    top = flt[0] if flt else {"score": 0.0, "title": "", "id": None}
    rows.append({"q": q, "exp": exp, "score": top["score"], "title": top["title"],
                 "top1": _match(top["title"], exp), "top3": any(_match(h["title"], exp) for h in flt[:3])})

R = pd.DataFrame(rows)
R["dev"] = np.arange(len(R)) % 2 == 0            # نصف الأسئلة لضبط العتبة، والنصف التاني لقياس نزيه
IN_ALL = R[R.exp != ""]

def eval_at(df, t):
    IN, OUT = df[df.exp != ""], df[df.exp == ""]
    return int(((IN.score >= t) & IN.top1).sum()), int((OUT.score < t).sum()), len(IN), len(OUT)

best_t, best = RERANK_MIN, -1
for t in np.arange(0.01, 0.95, 0.01):
    a_, b_, _, _ = eval_at(R[R.dev], t)
    if a_ + b_ > best + 1e-9:
        best, best_t = a_ + b_, round(float(t), 2)

if AUTO_CALIBRATE and len(R) >= 20:
    RERANK_MIN = best_t

print(f"RERANK_MIN المستخدمة: {RERANK_MIN} (اتضبطت على النصف الأول من الأسئلة بس)")
for name, df in (("نصف الضبط", R[R.dev]), ("النصف النزيه (ما استخدمناه في الضبط)", R[~R.dev])):
    a_, b_, n_in, n_out = eval_at(df, RERANK_MIN)
    print(f"{name}: {a_} من {n_in} اتقبلت صح، و{b_} من {n_out} أسئلة خارج القاعدة اترفضت صح")

# الأهم للشات بوت: هل السجل الصحيح موجود فعلاً في السياق اللي بيشوفه الموديل؟ (مش top-1 بس)
rec_ok = 0
for q, exp in zip(IN_ALL.q, IN_ALL.exp):
    ctx_ = select_context(retrieve(q, DEFAULT_COMPANY), q)
    rec_ok += any(_match(h["title"], exp) for h in ctx_)
print(f"\nسياق الموديل فيه السجل الصحيح: {rec_ok} من {len(IN_ALL)} (دي أهم نسبة. top-1 صح: {int(IN_ALL.top1.sum())}، top-3: {int(IN_ALL.top3.sum())})")

bad = IN_ALL[~IN_ALL.top1]
if len(bad):
    print("\nأسئلة السجل الصحيح ما جاء أول (راجعي العنوان أو أضيفي كلمات في حقل مرتبط):")
    for _, r in bad.iterrows():
        print(f"  {r.score:.2f} | {r.q}  ->  جاء: {r.title}  | المتوقع: {r.exp}")

leak = R[(R.exp == "") & (R.score >= RERANK_MIN)]
if len(leak):
    print("\nأسئلة خارج القاعدة اتقبلت غلط:")
    for _, r in leak.iterrows():
        print(f"  {r.score:.2f} | {r.q}  ->  {r.title}")
