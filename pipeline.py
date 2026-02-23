import pandas as pd
import config
import utils

def run_pipeline(policies_path, hcpcs_path, icd_path, output_path, topk_hcpcs, topk_icd, min_overlap):
    pol_df   = utils.load_policies(policies_path)
    hcpcs_df = utils.load_codes(hcpcs_path)
    icd_df   = utils.load_codes(icd_path)

    rows = []
    for row in pol_df.itertuples(index=False):
        pid, text = row.id, row.text
        ptoks = utils.tokenize(text)

        rule_codes = []  # or utils.apply_rules(text) if you kept rules
        s_h = utils.overlap_scores(ptoks, hcpcs_df["tokens"])
        s_i = utils.overlap_scores(ptoks, icd_df["tokens"])

        top_h = utils.pick_topk(s_h, hcpcs_df["code"], topk_hcpcs, min_overlap)
        top_i = utils.pick_topk(s_i, icd_df["code"], topk_icd,   min_overlap)

        seen, combined = set(), []
        for c in (rule_codes + top_h + top_i):
            if c not in seen:
                combined.append(c); seen.add(c)

        conf = utils.confidence(ptoks, s_h, s_i)
        rows.append({"id": pid, "codes": str(combined), "confidence": round(conf, 4)})

    out_df = pd.DataFrame(rows, columns=["id","codes","confidence"])
    utils.write_output(out_df, output_path)
