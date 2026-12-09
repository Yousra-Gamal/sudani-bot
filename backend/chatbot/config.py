"""Settings: paths, model names, and thresholds. Paths can be overridden with environment variables."""
import os
import random

import numpy as np
import torch

SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ---------------- Paths (override with environment variables) ----------------
KB_FILES            = os.environ.get("KB_FILES", "data/kb.txt").split(";")                       # knowledge base file(s)
EVAL_RETRIEVAL_PATH = os.environ.get("EVAL_RETRIEVAL_PATH", "data/eval_retrieval.csv")           # retrieval evaluation questions
ADAPTER_PATH        = os.environ.get("ADAPTER_PATH", "models/qwen3_sudanese_lora")               # the LoRA adapter
WORK_DIR            = os.environ.get("WORK_DIR", "outputs")
DEFAULT_COMPANY     = "sudani"
# -----------------------------------------------------------------------------

BASE_MODEL   = "Qwen/Qwen3-8B"
EMB_MODEL    = "BAAI/bge-m3"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
USE_LLM = os.environ.get("USE_LLM", "1") == "1"

RERANK_MIN        = 0.05   # أقل درجة للـ reranker عشان نعتبر المعلومة موثوقة (evaluate_retrieval.py can calibrate it)
AUTO_CALIBRATE    = False   # let evaluate_retrieval.py calibrate RERANK_MIN from the eval file
CONTEXT_DOCS      = 3      # أقصى عدد سجلات بتدخل في سياق الموديل
HISTORY_CHAR_BUDGET  = 6000   # المحادثة كلها بتتحفظ، والموديل بيشوف آخر جزء بيسع في الميزانية دي (بالحروف)
ROUTER_HISTORY_MSGS  = 6      # كم رسالة سابقة بيشوفها الموديل وهو بيفهم الرسالة الجديدة
SESSION_TIMEOUT_MIN  = 30     # بعد كم دقيقة سكوت المحادثة بتتعامل كمحادثة جديدة
OFFER_HUMAN_AFTER    = 2      # بعد كم فشل متتالي (ما لقينا معلومة، طلب توضيح، العميل قال الرد ما نفع) نعرض عليه موظف
NEG_OFFER_AFTER      = 3      # وبعد كم رسالة سلبية متتالية. العرض بيجي مرة واحدة وبعدها العدّادات بترجع صفر، وما في قفل

COMPANY_AR = {"sudani": "سوداني", "zain": "زين", "mtn": "إم تي إن"}
LOG_PATH   = os.path.join(WORK_DIR, "chat_log.jsonl")
os.makedirs(WORK_DIR, exist_ok=True)
print("device:", DEVICE)
