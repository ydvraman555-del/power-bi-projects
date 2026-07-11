# ============================================
# GITHUB ANALYTICS DASHBOARD
# MAIN PIPELINE ENTRY POINT
# ============================================
# Run this file to start the pipeline:
# python main.py
# ============================================

import os
import sys
import logging
import time
from datetime import datetime
from colorama import Fore, Style, init

# PERMANENT FIX FOR WINDOWS ENCODING
# Must be at top before anything prints
os.environ["PYTHONIOENCODING"] = "utf-8"

# Reconfigure stdout for utf-8
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

init(autoreset=True)

# Add project root to path
sys.path.append(os.path.dirname(
    os.path.abspath(__file__)))


# ============================================
# SECTION 1: LOGGING SETUP
# ============================================

def setup_logging():
    """
    Setup logging to both file and console.
    Creates logs directory if not exists.
    """
    os.makedirs("logs", exist_ok=True)
    log_file = "logs/pipeline.log"

    # Use UTF-8 for log file
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s "
            "| %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(
                log_file,
                encoding="utf-8"
            ),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


# ============================================
# SECTION 2: BANNER AND HEADERS
# All plain ASCII - works on all Windows
# ============================================

def print_banner():
    """
    Print pipeline start banner.
    Plain ASCII only - Windows compatible.
    """
    print("")
    print(Fore.CYAN +
        "*" * 65)
    print(Fore.GREEN +
        "  GITHUB ANALYTICS DASHBOARD")
    print(Fore.WHITE +
        "  Real-time Developer Ecosystem"
        " Intelligence")
    print(Fore.WHITE +
        "  Powered by GitHub API + BigQuery")
    print(Fore.CYAN +
        "*" * 65)
    print("")


def step_header(step_num, total_steps, title):
    """
    Print step header.
    Plain ASCII only - Windows compatible.
    """
    print("")
    print(Fore.CYAN +
        "-" * 65)
    print(Fore.CYAN +
        f"  STEP {step_num}/{total_steps}: "
        f"{title}")
    print(Fore.CYAN +
        "-" * 65)


def print_success_summary(enriched_data, duration):
    """
    Print pipeline success summary.
    Plain ASCII only - Windows compatible.
    """
    print("")
    print(Fore.CYAN + "=" * 65)
    print(Fore.GREEN +
        "  [SUCCESS] PIPELINE COMPLETED!")
    print(Fore.GREEN +
        f"  [+] Companies tracked: "
        f"{len(enriched_data['companies'])}")
    print(Fore.GREEN +
        f"  [+] Trending repos: "
        f"{len(enriched_data['trending_repos'])}")
    print(Fore.GREEN +
        f"  [+] Languages tracked: "
        f"{len(enriched_data['languages'])}")
    print(Fore.GREEN +
        f"  [+] Health records: "
        f"{len(enriched_data['repo_health'])}")
    print(Fore.GREEN +
        f"  [+] India ecosystem: "
        f"{len(enriched_data['india_ecosystem'])}")
    print(Fore.GREEN +
        f"  [+] Run time: {duration} seconds")
    print(Fore.CYAN + "=" * 65)
    print("")


# ============================================
# SECTION 3: PIPELINE
# ============================================

def run_pipeline():
    """
    Run complete data pipeline.
    Fetches, Cleans, Calculates, Loads.
    Returns True if successful.
    """
    start_time = time.time()
    logger = setup_logging()

    print_banner()

    logger.info("=" * 50)
    logger.info("PIPELINE STARTED")
    logger.info(f"Time: {datetime.now()}")
    logger.info("=" * 50)

    total_steps = 5

    try:
        # ====================================
        # STEP 1: VERIFY BIGQUERY
        # ====================================
        step_header(
            1, total_steps,
            "VERIFYING BIGQUERY CONNECTION"
        )

        from pipeline.bigquery_handler import (
            verify_setup,
            create_all_tables
        )

        logger.info(
            "Verifying BigQuery setup...")
        bq_ready = verify_setup()

        if not bq_ready:
            logger.error(
                "BigQuery setup failed!")
            print(Fore.RED +
                "[FAIL] BigQuery not ready.")
            print(Fore.YELLOW +
                "Fix BigQuery config first.")
            return False

        create_all_tables()
        logger.info("BigQuery ready")

        # ====================================
        # STEP 2: COLLECT GITHUB DATA
        # ====================================
        step_header(
            2, total_steps,
            "COLLECTING GITHUB API DATA"
        )

        from pipeline.collector import (
            fetch_all_companies_data
        )

        logger.info(
            "Starting GitHub data collection...")
        raw_data = fetch_all_companies_data()

        if raw_data is None:
            logger.error(
                "Data collection failed!")
            print(Fore.RED +
                "[FAIL] Data collection failed.")
            print(Fore.YELLOW +
                "Check GitHub token and "
                "internet connection.")
            return False

        companies_count = len(
            raw_data.get("companies", []))
        repos_count = len(
            raw_data.get("trending_repos", []))

        logger.info(
            f"Collected: {companies_count} "
            f"companies, {repos_count} repos")

        # ====================================
        # STEP 3: CLEAN DATA
        # ====================================
        step_header(
            3, total_steps,
            "CLEANING AND VALIDATING DATA"
        )

        from pipeline.cleaner import clean_all

        logger.info("Cleaning data...")
        cleaned_data = clean_all(raw_data)

        if cleaned_data is None:
            logger.error(
                "Data cleaning failed!")
            print(Fore.RED +
                "[FAIL] Data cleaning failed.")
            return False

        logger.info(
            f"Cleaned: "
            f"{len(cleaned_data['companies'])}"
            f" companies")

        # ====================================
        # STEP 4: CALCULATE METRICS
        # ====================================
        step_header(
            4, total_steps,
            "CALCULATING KPI METRICS"
        )

        from pipeline.calculator import (
            calculate_all_metrics
        )

        logger.info("Calculating metrics...")
        enriched_data = calculate_all_metrics(
            cleaned_data)

        if enriched_data is None:
            logger.error(
                "Metric calculation failed!")
            print(Fore.RED +
                "[FAIL] Metric calculation "
                "failed.")
            return False

        logger.info(
            "All metrics calculated")

        # ====================================
        # STEP 5: LOAD TO BIGQUERY
        # ====================================
        step_header(
            5, total_steps,
            "LOADING DATA INTO BIGQUERY"
        )

        from pipeline.exporter import (
            load_all_to_bigquery
        )

        logger.info(
            "Loading to BigQuery...")
        load_results = load_all_to_bigquery(
            enriched_data)

        if load_results is None:
            logger.error(
                "BigQuery load failed!")
            print(Fore.RED +
                "[FAIL] BigQuery load failed.")
            return False

        logger.info(
            "Data loaded to BigQuery")

        # ====================================
        # SUCCESS
        # ====================================
        end_time = time.time()
        duration = round(
            end_time - start_time, 2)

        print_success_summary(
            enriched_data, duration)

        logger.info("=" * 50)
        logger.info("PIPELINE SUCCESS")
        logger.info(
            f"Duration: {duration} seconds")
        logger.info(
            f"Companies: "
            f"{len(enriched_data['companies'])}"
        )
        logger.info("=" * 50)

        return True

    except KeyboardInterrupt:
        print(Fore.YELLOW +
            "[STOPPED] Pipeline stopped by user")
        logger.warning(
            "Pipeline stopped by user")
        return False

    except Exception as e:
        end_time = time.time()
        duration = round(
            end_time - start_time, 2)

        print(Fore.RED +
            f"\n[FAIL] PIPELINE FAILED!")
        print(Fore.RED +
            f"Error: {str(e)}")
        print(Fore.YELLOW +
            f"Time before failure: "
            f"{duration} seconds")

        logger.error("=" * 50)
        logger.error("PIPELINE FAILED")
        logger.error(f"Error: {str(e)}")
        logger.error(
            f"Duration: {duration} seconds")
        logger.error("=" * 50)

        import traceback
        logger.error(traceback.format_exc())

        return False


# ============================================
# SECTION 4: ENTRY POINT
# ============================================

if __name__ == "__main__":
    success = run_pipeline()

    if success:
        print(Fore.GREEN +
            "[SUCCESS] Pipeline Complete")
        print(Fore.GREEN +
            "[INFO] Data ready for Power BI")
        print(Fore.CYAN +
            "[INFO] Open Power BI and "
            "connect to BigQuery")
        sys.exit(0)
    else:
        print(Fore.RED +
            "[FAIL] Pipeline failed.")
        print(Fore.YELLOW +
            "Check logs/pipeline.log "
            "for details")
        sys.exit(1)
