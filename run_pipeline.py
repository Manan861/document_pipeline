import argparse
import config
import pipeline

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Policybot Inference Pipeline")
    parser.add_argument("--input", default=config.POLICIES, help="Path to input policies CSV")
    parser.add_argument("--output", default=config.OUTPUT, help="Path to output CSV or JSON")
    args = parser.parse_args()


    pipeline.run_pipeline(
        policies_path=config.POLICIES,
        hcpcs_path=config.HCPCS,
        icd_path=config.ICD,
        output_path=config.OUTPUT,
        topk_hcpcs=config.TOPK_HCPCS,
        topk_icd=config.TOPK_ICD,
        min_overlap=config.MIN_OVERLAP,
    )