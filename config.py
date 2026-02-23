import os

POLICIES = os.getenv("POLICIES", "policies_cleaned.csv")
HCPCS    = os.getenv("HCPCS",    "hcpcs.csv")
ICD      = os.getenv("ICD",      "icd10cm.csv")
OUTPUT   = os.getenv("OUTPUT",   "inferred_codes.csv")


TOPK_HCPCS  = int(os.getenv("TOPK_HCPCS",  "5"))
TOPK_ICD    = int(os.getenv("TOPK_ICD",    "3"))
MIN_OVERLAP = int(os.getenv("MIN_OVERLAP", "2"))