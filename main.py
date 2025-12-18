import argparse
from etl.pipeline import run_pipeline
from utils.logger import get_logger


logger = get_logger("main")


def main():
    parser = argparse.ArgumentParser(description="Run phone validator ETL")
    parser.add_argument(
        "--file", "-f", required=True, help="Input file path (.xlsx or .csv)"
    )
    parser.add_argument(
        "--country", "-c", required=True, help="Country code, e.g., GT, MX"
    )
    parser.add_argument("--export", "-e", required=False, help="Output file path (CSV)")
    parser.add_argument("--save-db", action="store_true", help="Save results to DB")
    args = parser.parse_args()

    out_dir = "data/output"
    if args.export:
        # if a full path given, use containing dir
        import os

        out_dir = os.path.dirname(args.export) or out_dir

    logger.info("Running pipeline for %s", args.file)
    res = run_pipeline(
        args.file, args.country, output_dir=out_dir, save_db=args.save_db
    )
    logger.info(
        "Processed: %s inserted: %s output: %s",
        res["processed"],
        res["inserted"],
        res["output_path"],
    )


if __name__ == "__main__":
    main()
