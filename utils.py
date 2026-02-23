import re
import sys
import csv
from math import sqrt
import pandas as pd

_WS = re.compile(r"\s+")
_PUNCT = re.compile(r"[^\w\s]")

def clean(s):
    if not isinstance(s, str):
        return ""
    s = s.lower()
    s = _PUNCT.sub(" ", s)
    s = _WS.sub(" ", s).strip()
    return s

def tokenize(s):
    return set(w for w in clean(s).split() if w)

def _read_csv_flex(path):
    csv.field_size_limit(sys.maxsize)
    return pd.read_csv(
        path,
        engine="python",
        sep=None,         
        dtype=str,    
        encoding="utf-8-sig" 
    )

def _pick(cols_map, candidates):

    for c in candidates:
        if c in cols_map:
            return cols_map[c]
    return None

def load_policies(path):
    df = _read_csv_flex(path)
    cols_map = {str(c).strip().lower(): c for c in df.columns}
    id_col   = _pick(cols_map, ["id", "policy_id", "doc_id", "document_id"])
    text_col = _pick(cols_map, ["text", "cleaned_policy_text", "clean_text", "policy_text", "content", "body"])

    if id_col is None or text_col is None:
        raise ValueError(
            f"Could not find id/text columns in {path}. Found: {list(df.columns)}. "
            f"Expect something like id/policy_id and text/cleaned_policy_text."
        )

    df = df[[id_col, text_col]].rename(columns={id_col: "id", text_col: "text"}).dropna()
    return df

def load_codes(path):
    df = _read_csv_flex(path)
    cols_map = {str(c).strip().lower(): c for c in df.columns}
    code_col = _pick(cols_map, ["code", "cpt", "hcpcs", "codes", "icd", "icd10", "icd10_code"])
    desc_col = _pick(cols_map, ["description", "desc", "long_description", "short_description", "title", "name"])

    if code_col is None or desc_col is None:
        raise ValueError(
            f"Could not find code/description columns in {path}. Found: {list(df.columns)}."
        )

    df = df[[code_col, desc_col]].rename(columns={code_col: "code", desc_col: "description"}).dropna()
    df["tokens"] = df["description"].map(tokenize)
    return df

def write_output(df, path):
    df.to_csv(path, index=False)


def overlap_scores(policy_tokens, catalog_tokens_col):
    return [len(policy_tokens & toks) for toks in catalog_tokens_col]

def pick_topk(scores, codes_col, k, min_overlap):
    codes = list(codes_col)
    idxs = list(range(len(scores)))
    idxs.sort(key=lambda i: scores[i], reverse=True)
    out = []
    for i in idxs[:k]:
        if scores[i] >= min_overlap:
            out.append(str(codes[i]))
    return out

def confidence(policy_tokens, scores_h, scores_i):
    best = 0
    if scores_h: best = max(best, max(scores_h))
    if scores_i: best = max(best, max(scores_i))
    denom = sqrt(max(1, len(policy_tokens))) + 5.0
    return min(1.0, best / denom)
