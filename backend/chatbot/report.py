"""Customer feedback logging and the error report. Run: python -m chatbot.report"""
import datetime
import json
import os

import pandas as pd

from .config import LOG_PATH, WORK_DIR
from .text_utils import mask_pii

FEEDBACK_PATH = os.path.join(WORK_DIR, "feedback.jsonl")

def feedback(session_id, rating, comment=""):
    rec = {"t": datetime.datetime.now().isoformat(timespec="seconds"), "session": session_id,
           "rating": rating, "comment": mask_pii(comment)}
    with open(FEEDBACK_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def error_report(top=15):
    if not os.path.exists(LOG_PATH):
        print("ما في سجل لسه"); return
    df = pd.DataFrame([json.loads(l) for l in open(LOG_PATH, encoding="utf-8")])
    print("عدد الرسائل:", len(df), "| عدد المحادثات:", df.session.nunique())
    print("\nتوزيع المسارات:\n" + df.route.value_counts().to_string())
    for key, title in (("no_info", "أسئلة ما لقينا لها جواب في القاعدة (ضيفي ليها سجلات)"),
                       ("fallback_doc", "ردود فشلت في الفحص (اتحوّلت لنص المعلومة)"),
                       ("emergency", "ردود طوارئ")):
        sub = df[df.route.str.startswith(key)]
        if len(sub):
            print(f"\n{title}: {len(sub)}"); print(sub.msg.head(top).to_string(index=False))
    probs = [p for v in df.validation if isinstance(v, list) for a in v for p in a.get("problems", [])]
    if probs:
        print("\nأكتر مشاكل الفحص تكراراً:\n" + pd.Series(probs).value_counts().head(8).to_string())

if __name__ == "__main__":
    error_report()
