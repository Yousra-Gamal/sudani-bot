"""Parses the knowledge-base text file into records (builds KB and REC at import)."""
import datetime
import os
import re

import pandas as pd

from .config import DEFAULT_COMPANY, KB_FILES

def parse_kb_file(path):
    raw = open(path, encoding="utf-8").read().replace("﻿", "")
    company, cur, recs = DEFAULT_COMPANY, None, []
    keys = (("الفئة:", "category"), ("مرتبط:", "syn"), ("تنبيه:", "caution"), ("صالح حتى:", "valid_until"))
    for line in raw.splitlines():
        l = line.strip()
        m = re.match(r"^@company:\s*(\w+)", l)
        if m:
            company = m.group(1).lower(); continue
        if l.startswith("## "):
            if cur: recs.append(cur)
            cur = {"company": company, "title": l[3:].strip(), "category": "info", "syn": "", "caution": "",
                   "valid_until": None, "body": [], "source": os.path.basename(path)}
            continue
        if cur is None or not l:
            continue
        for k, f in keys:
            if l.startswith(k):
                cur[f] = l[len(k):].strip(); break
        else:
            cur["body"].append(l)
    if cur: recs.append(cur)
    for r in recs:
        assert r["body"], f"سجل بدون محتوى: {r['title']}"
        r["text"] = r["title"] + "\n" + "\n".join(r["body"]) + (("\nتنبيه للمساعد: " + r["caution"]) if r["caution"] else "")
        r["index_text"] = r["text"] + "\n" + r["syn"]
    return recs

records = []
for p in KB_FILES:
    records += parse_kb_file(p)
today = datetime.date.today().isoformat()
records = [r for r in records if not r.get("valid_until") or r["valid_until"] >= today]
KB = pd.DataFrame(records)
KB.insert(0, "id", range(len(KB)))
REC = KB.set_index("id").to_dict("index")
print("عدد السجلات:", len(KB), "| فيها تنبيه:", int((KB.caution != "").sum()))
print(KB.groupby(["company", "category"]).size().to_string())
