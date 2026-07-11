# ============================================
# COMPLETE PIPELINE TESTING SYSTEM
# Tests every component before Power BI
# ============================================

import os
import sys
import time
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

# Add project root to path
sys.path.append(os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__))))


# ============================================
# TEST RESULT TRACKING
# ============================================

class TestResults:
    """Track test results across all tests."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.results = []

    def add_pass(self, test_name):
        self.passed += 1
        self.results.append(
            ("PASS", test_name, None))
        print(Fore.GREEN +
            f"  [PASS] {test_name}")

    def add_fail(self, test_name, error):
        self.failed += 1
        self.results.append(
            ("FAIL", test_name, str(error)))
        print(Fore.RED +
            f"  [FAIL] {test_name}")
        print(Fore.YELLOW +
            f"         Error: {error}")

    def show_summary(self):
        total = self.passed + self.failed
        print("")
        print(Fore.CYAN + "=" * 60)
        print(Fore.CYAN + "  TEST SUMMARY")
        print(Fore.CYAN + "=" * 60)
        print(Fore.GREEN +
            f"  Tests Passed: {self.passed}")
        print(Fore.RED +
            f"  Tests Failed: {self.failed}")
        print(Fore.CYAN +
            f"  Total Tests:  {total}")

        if self.failed == 0:
            print("")
            print(Fore.GREEN +
                "  [SUCCESS] ALL TESTS PASSED")
            print(Fore.GREEN +
                "  Pipeline is production ready")
            print(Fore.GREEN +
                "  Safe to proceed to Power BI")
        else:
            print("")
            print(Fore.RED +
                f"  [WARNING] {self.failed} "
                f"TESTS FAILED")
            print(Fore.YELLOW +
                "  Fix failures before Power BI")

            print("")
            print(Fore.YELLOW +
                "  FAILED TESTS:")
            for result in self.results:
                if result[0] == "FAIL":
                    print(Fore.RED +
                        f"    -> {result[1]}")
                    print(Fore.YELLOW +
                        f"       {result[2]}")

        print(Fore.CYAN + "=" * 60)
        return self.failed == 0


# Global results object
results = TestResults()


# ============================================
# TEST CATEGORY 1: CONFIGURATION
# ============================================

def test_config_files_exist():
    """Test 1: Config files exist."""
    test_name = "Config files exist"
    try:
        from config import config
        from config import settings

        assert hasattr(config, "GITHUB_TOKEN")
        assert hasattr(
            config, "BIGQUERY_PROJECT_ID")
        assert hasattr(
            config, "BIGQUERY_DATASET_ID")
        assert hasattr(
            config, "BIGQUERY_KEY_PATH")
        assert hasattr(settings, "COMPANIES")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_github_token_set():
    """Test 2: GitHub token is set."""
    test_name = "GitHub token configured"
    try:
        from config.config import GITHUB_TOKEN

        assert GITHUB_TOKEN
        assert GITHUB_TOKEN != \
            "your_github_token_here"
        assert len(GITHUB_TOKEN) > 20

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_bigquery_key_exists():
    """Test 3: BigQuery key file exists."""
    test_name = "BigQuery key file exists"
    try:
        from config.config import (
            BIGQUERY_KEY_PATH
        )

        assert os.path.exists(
            BIGQUERY_KEY_PATH)

        # Verify it is JSON
        import json
        with open(BIGQUERY_KEY_PATH) as f:
            key_data = json.load(f)
            assert "type" in key_data
            assert key_data["type"] == \
                "service_account"

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# TEST CATEGORY 2: GITHUB API
# ============================================

def test_github_api_connection():
    """Test 4: GitHub API responds."""
    test_name = "GitHub API connection"
    try:
        import requests
        from config.config import GITHUB_TOKEN

        headers = {
            "Authorization":
                f"Bearer {GITHUB_TOKEN}",
            "Accept":
                "application/vnd.github.v3+json"
        }

        response = requests.get(
            "https://api.github.com/rate_limit",
            headers=headers,
            timeout=10
        )

        assert response.status_code == 200

        data = response.json()
        remaining = data["rate"]["remaining"]
        assert remaining > 0

        print(Fore.WHITE +
            f"         (API calls remaining: "
            f"{remaining}/5000)")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_github_org_fetch():
    """Test 5: Can fetch org data."""
    test_name = "Fetch org data (Google)"
    try:
        from pipeline.collector import (
            fetch_org_data
        )

        data = fetch_org_data("google")

        assert data is not None
        assert "org_name" in data
        assert data["org_name"] == "google"
        assert data["public_repos"] > 0

        print(Fore.WHITE +
            f"         (Google has "
            f"{data['public_repos']} "
            f"public repos)")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_github_repos_fetch():
    """Test 6: Can fetch org repos."""
    test_name = "Fetch org repos"
    try:
        from pipeline.collector import (
            fetch_org_repos
        )

        repos = fetch_org_repos("google")

        assert len(repos) > 0
        assert "name" in repos[0]
        assert "stars" in repos[0]

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_trending_repos_fetch():
    """Test 7: Can fetch trending repos."""
    test_name = "Fetch trending repos"
    try:
        from pipeline.collector import (
            fetch_trending_repos
        )

        trending = fetch_trending_repos()

        assert len(trending) > 0
        assert "repo_name" in trending[0]
        assert "stars" in trending[0]

        print(Fore.WHITE +
            f"         (Fetched "
            f"{len(trending)} "
            f"trending repos)")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# TEST CATEGORY 3: BIGQUERY
# ============================================

def test_bigquery_connection():
    """Test 8: BigQuery connects."""
    test_name = "BigQuery connection"
    try:
        from pipeline.bigquery_handler import (
            get_bigquery_client
        )

        client = get_bigquery_client()
        assert client is not None

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_bigquery_query():
    """Test 9: BigQuery can run queries."""
    test_name = "BigQuery query execution"
    try:
        from pipeline.bigquery_handler import (
            test_connection
        )

        success = test_connection()
        assert success is True

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_bigquery_tables_exist():
    """Test 10: All 6 tables exist."""
    test_name = "All 6 BigQuery tables exist"
    try:
        from pipeline.bigquery_handler import (
            get_row_count
        )

        expected_tables = [
            "company_stats",
            "trending_repos",
            "language_trends",
            "repo_health",
            "daily_snapshot",
            "india_ecosystem"
        ]

        for table in expected_tables:
            count = get_row_count(table)
            # Just check no exception thrown
            assert count >= 0

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_bigquery_has_data():
    """Test 11: Tables have data."""
    test_name = "BigQuery tables have data"
    try:
        from pipeline.bigquery_handler import (
            get_row_count
        )

        # Check company_stats has data
        count = get_row_count("company_stats")
        assert count > 0

        print(Fore.WHITE +
            f"         (company_stats has "
            f"{count} rows)")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# TEST CATEGORY 4: DATA PROCESSING
# ============================================

def test_data_cleaner():
    """Test 12: Data cleaner works."""
    test_name = "Data cleaner functions"
    try:
        from pipeline.cleaner import (
            safe_int,
            safe_float,
            safe_string
        )

        # Test safe_int
        assert safe_int(None) == 0
        assert safe_int("123") == 123
        assert safe_int(45.6) == 45

        # Test safe_float
        assert safe_float(None) == 0.0
        assert safe_float("1.5") == 1.5

        # Test safe_string
        assert safe_string(None) == "Unknown"
        assert safe_string("hello") == "hello"
        assert safe_string("") == "Unknown"

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_metric_calculator():
    """Test 13: Metric calculator works."""
    test_name = "Metric calculator functions"
    try:
        from pipeline.calculator import (
            normalize_score,
            get_activity_status,
            get_health_status,
            generate_id
        )

        # Test normalization
        score = normalize_score(50, 0, 100)
        assert 0 <= score <= 100

        # Test status labels
        assert get_activity_status(85) == \
            "EXCELLENT"
        assert get_activity_status(65) == \
            "ACTIVE"
        assert get_activity_status(45) == \
            "MODERATE"
        assert get_activity_status(20) == "LOW"

        # Test ID generation
        id1 = generate_id()
        id2 = generate_id()
        assert id1 != id2
        assert len(id1) > 10

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# TEST CATEGORY 5: LOGGING
# ============================================

def test_logs_folder_exists():
    """Test 14: Logs folder exists."""
    test_name = "Logs folder exists"
    try:
        assert os.path.exists("logs")
        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_pipeline_log_exists():
    """Test 15: Pipeline log written."""
    test_name = "Pipeline log file exists"
    try:
        log_path = "logs/pipeline.log"
        assert os.path.exists(log_path)

        # Check file has content
        size = os.path.getsize(log_path)
        assert size > 0

        print(Fore.WHITE +
            f"         (Log file size: "
            f"{size} bytes)")

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# TEST CATEGORY 6: SECURITY
# ============================================

def test_gitignore_exists():
    """Test 16: .gitignore exists."""
    test_name = ".gitignore file exists"
    try:
        assert os.path.exists(".gitignore")

        with open(".gitignore") as f:
            content = f.read()

        # Check critical entries
        assert "config/config.py" in content
        assert "bigquery_key.json" in content

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


def test_secrets_not_in_template():
    """Test 17: No secrets in template."""
    test_name = "Template has no real secrets"
    try:
        from config import config_template

        # Should be placeholders
        assert "your_github_token_here" in \
            config_template.GITHUB_TOKEN
        assert "your_gcp_project_id" in \
            config_template.BIGQUERY_PROJECT_ID

        results.add_pass(test_name)
        return True
    except Exception as e:
        results.add_fail(test_name, e)
        return False


# ============================================
# MAIN TEST RUNNER
# ============================================

def run_all_tests():
    """Run all tests in order."""

    print("")
    print(Fore.CYAN + "=" * 60)
    print(Fore.CYAN +
        "  GITHUB ANALYTICS PIPELINE TESTS")
    print(Fore.CYAN +
        "  Complete System Verification")
    print(Fore.CYAN + "=" * 60)
    print("")

    start_time = time.time()

    # Category 1: Configuration
    print(Fore.YELLOW +
        "[1/6] CONFIGURATION TESTS")
    test_config_files_exist()
    test_github_token_set()
    test_bigquery_key_exists()
    print("")

    # Category 2: GitHub API
    print(Fore.YELLOW +
        "[2/6] GITHUB API TESTS")
    test_github_api_connection()
    test_github_org_fetch()
    test_github_repos_fetch()
    test_trending_repos_fetch()
    print("")

    # Category 3: BigQuery
    print(Fore.YELLOW +
        "[3/6] BIGQUERY TESTS")
    test_bigquery_connection()
    test_bigquery_query()
    test_bigquery_tables_exist()
    test_bigquery_has_data()
    print("")

    # Category 4: Data Processing
    print(Fore.YELLOW +
        "[4/6] DATA PROCESSING TESTS")
    test_data_cleaner()
    test_metric_calculator()
    print("")

    # Category 5: Logging
    print(Fore.YELLOW +
        "[5/6] LOGGING TESTS")
    test_logs_folder_exists()
    test_pipeline_log_exists()
    print("")

    # Category 6: Security
    print(Fore.YELLOW +
        "[6/6] SECURITY TESTS")
    test_gitignore_exists()
    test_secrets_not_in_template()
    print("")

    # Show summary
    end_time = time.time()
    duration = round(end_time - start_time, 2)

    success = results.show_summary()

    print("")
    print(Fore.WHITE +
        f"  Test duration: {duration} seconds")
    print("")

    return success


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
