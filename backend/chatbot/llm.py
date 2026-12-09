"""Loads Qwen3-8B (4-bit) with the QLoRA adapter and exposes llm_generate()."""
import contextlib
import os

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from .config import ADAPTER_PATH, BASE_MODEL, USE_LLM


LLM_READY = False
if USE_LLM:
    use_bf16 = torch.cuda.get_device_capability()[0] >= 8
    dt = torch.bfloat16 if use_bf16 else torch.float16
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                             bnb_4bit_compute_dtype=dt)
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, quantization_config=bnb, device_map={"": 0}, dtype=dt)
    if os.path.isdir(ADAPTER_PATH):
        model = PeftModel.from_pretrained(model, ADAPTER_PATH)
        print("اتحمّل الـ adapter من", ADAPTER_PATH)
    else:
        print("تحذير: ما لقيت الـ adapter في", ADAPTER_PATH, "- الموديل شغال بدون فاين تيونق (اللهجة حتكون أضعف)")
    model.eval()
    LLM_READY = True

@torch.no_grad()
def llm_generate(messages, temperature=0.4, max_new_tokens=300, adapter=True):
    prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    enc = tok(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    kw = dict(max_new_tokens=max_new_tokens, pad_token_id=tok.pad_token_id)
    if temperature > 0:
        kw.update(do_sample=True, temperature=temperature, top_p=0.8, top_k=20, repetition_penalty=1.05)
    else:
        kw.update(do_sample=False)
    ctx = model.disable_adapter() if (not adapter and hasattr(model, "disable_adapter")) else contextlib.nullcontext()
    with ctx:
        out = model.generate(**enc, **kw)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
