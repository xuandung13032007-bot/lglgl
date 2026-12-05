import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "scripts"))
from skill_data_prep import run_data_prep
from skill_eda import run_eda
from skill_kpi_diagnostics import run_kpi_diagnostics
from skill_qa_testing import run_qa_tests


def run_full_agent(data_dir: str = "Du_lieu/De_04", out_dir: str = "outputs", extra_batch: str = None, replace_csv: str = None, run_tests: bool = True) -> dict:
    log_dir = Path("/tmp/logs") if os.environ.get("VERCEL") else Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=str(log_dir / "agent_run.log"),
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        encoding="utf-8",
        force=True
    )

    t0 = time.perf_counter()
    logging.info("=== START DATA ANALYTICS AGENT (CHO VIET SO - DE 04) ===")
    logging.info(f"data_dir={data_dir}, out_dir={out_dir}, extra_batch={extra_batch}")

    # Skill 1: Data Prep (Checkpoints 1 & 2)
    dq = run_data_prep(data_dir, out_dir, extra_batch_path=extra_batch, replace_csv_path=replace_csv, write_outputs=True)
    logging.info(f"[Skill 1 - Data Prep] PASS | clean={dq['clean_count']}, quarantine={dq['quarantine_count']}, dup={dq['duplicate_count']}")

    # Skill 2: EDA
    eda = run_eda(str(Path(out_dir) / "clean.csv"), out_dir)
    logging.info(f"[Skill 2 - EDA] PASS | completed_n={eda['completed_revenue_stats']['count']}, spearman={eda['correlation']['spearman_rho']}")

    # Skill 3: KPI & Diagnostics (Checkpoint 3)
    kpi = run_kpi_diagnostics(str(Path(out_dir) / "clean.csv"), data_dir, out_dir)
    logging.info(f"[Skill 3 - KPI & Diagnostics] PASS | Q4-Q3 rev={kpi['q4_vs_q3_delta_revenue_vnd']:,.0f}, cp3={kpi['checkpoint_3_pass']}")

    # Skill 4: QA & Testing
    qa = None
    if run_tests:
        qa = run_qa_tests(data_dir, out_dir)
        logging.info(f"[Skill 4 - QA Testing] PASS | {qa['passed_tests']}/{qa['total_tests']} tests passed")

    total_sec = round(time.perf_counter() - t0, 3)
    logging.info(f"=== AGENT COMPLETED in {total_sec}s ===")

    return {
        "status": "SUCCESS",
        "elapsed_seconds": total_sec,
        "checkpoints": {
            "checkpoint_1_schema_and_quality": dq["checkpoint_1_pass"],
            "checkpoint_2_reconcile_and_antifanout": dq["checkpoint_2_pass"],
            "checkpoint_3_kpi_reconciliation": kpi["checkpoint_3_pass"]
        },
        "data_quality": dq,
        "eda": eda,
        "kpi": kpi,
        "qa": qa
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="Du_lieu/De_04")
    parser.add_argument("--out-dir", default="outputs")
    parser.add_argument("--extra-batch", default=None)
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()
    res = run_full_agent(args.data_dir, args.out_dir, args.extra_batch, run_tests=not args.skip_tests)
    print(json.dumps({
        "status": res["status"],
        "elapsed_seconds": res["elapsed_seconds"],
        "checkpoints": res["checkpoints"],
        "qa_passed": f"{res['qa']['passed_tests']}/{res['qa']['total_tests']}" if res["qa"] else "skipped"
    }, ensure_ascii=False, indent=2))
