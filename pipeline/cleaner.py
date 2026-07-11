# ============================================
# DATA CLEANER
# Cleans and validates raw API data
# ============================================

import os
import sys
from datetime import datetime, date
from colorama import Fore, Style, init

init(autoreset=True)

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from config.settings import (
    ACTIVITY_THRESHOLDS,
    HEALTH_THRESHOLDS,
    VELOCITY_THRESHOLDS
)


# ============================================
# SECTION 1: HELPER FUNCTIONS
# ============================================

def safe_int(value, default=0):
    """
    Safely convert value to integer.
    Returns default if conversion fails.
    """
    try:
        if value is None:
            return default
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """
    Safely convert value to float.
    Returns default if conversion fails.
    """
    try:
        if value is None:
            return default
        return round(float(value), 4)
    except (ValueError, TypeError):
        return default


def safe_string(value, default="Unknown"):
    """
    Safely convert value to string.
    Returns default if None or empty.
    """
    try:
        if value is None:
            return default
        result = str(value).strip()
        return result if result else default
    except Exception:
        return default


def safe_date(value):
    """
    Safely parse date string.
    Returns today if parsing fails.
    """
    try:
        if isinstance(value, date):
            return value
        if value:
            parsed = datetime.strptime(
                value,
                "%Y-%m-%dT%H:%M:%SZ"
            )
            return parsed.date()
        return date.today()
    except Exception:
        return date.today()


def days_since(date_string):
    """
    Calculate days between date and today.
    Returns integer days or 999 if error.
    """
    try:
        if not date_string:
            return 999
        parsed = datetime.strptime(
            date_string,
            "%Y-%m-%dT%H:%M:%SZ"
        )
        return (datetime.now() - parsed).days
    except Exception:
        return 999


def get_activity_status(score):
    """
    Convert activity score to status label.
    """
    thresholds = ACTIVITY_THRESHOLDS
    if score >= thresholds["EXCELLENT"]:
        return "EXCELLENT"
    elif score >= thresholds["ACTIVE"]:
        return "ACTIVE"
    elif score >= thresholds["MODERATE"]:
        return "MODERATE"
    else:
        return "LOW"


def get_health_status(score):
    """
    Convert health score to status label.
    """
    thresholds = HEALTH_THRESHOLDS
    if score >= thresholds["EXCELLENT"]:
        return "EXCELLENT"
    elif score >= thresholds["GOOD"]:
        return "GOOD"
    elif score >= thresholds["FAIR"]:
        return "FAIR"
    else:
        return "POOR"


def get_velocity_status(velocity):
    """
    Convert star velocity to status label.
    """
    thresholds = VELOCITY_THRESHOLDS
    if velocity >= thresholds["VIRAL"]:
        return "VIRAL"
    elif velocity >= thresholds["RISING"]:
        return "RISING"
    elif velocity >= thresholds["STABLE"]:
        return "STABLE"
    else:
        return "DECLINING"


# ============================================
# SECTION 2: COMPANY DATA CLEANING
# ============================================

def clean_company_record(raw_record):
    """
    Clean a single company data record.
    Returns cleaned dict ready for BigQuery.
    """
    try:
        cleaned = {
            "company_name": safe_string(
                raw_record.get("company_name"),
                "Unknown Company"
            ),
            "github_org": safe_string(
                raw_record.get("github_org"),
                "unknown"
            ),
            "category": safe_string(
                raw_record.get("category"),
                "unknown"
            ),
            "total_repos": safe_int(
                raw_record.get("total_repos")
            ),
            "total_stars": safe_int(
                raw_record.get("total_stars")
            ),
            "total_forks": safe_int(
                raw_record.get("total_forks")
            ),
            "active_repos_30d": safe_int(
                raw_record.get("active_repos_30d")
            ),
            "total_commits_30d": safe_int(
                raw_record.get("total_commits_30d")
            ),
            "open_issues": safe_int(
                raw_record.get("open_issues")
            ),
            "closed_issues_30d": safe_int(
                raw_record.get("closed_issues_30d")
            ),
            "open_prs": safe_int(
                raw_record.get("open_prs")
            ),
            "merged_prs_30d": safe_int(
                raw_record.get("merged_prs_30d")
            ),
            "total_contributors": safe_int(
                raw_record.get("total_contributors")
            ),
            "top_language": safe_string(
                raw_record.get("top_language"),
                "Unknown"
            ),
            "avg_issue_close_days": safe_float(
                raw_record.get(
                    "avg_issue_close_days")
            ),
            "newest_repo": safe_string(
                raw_record.get("newest_repo"), ""
            ),
            "most_starred_repo": safe_string(
                raw_record.get(
                    "most_starred_repo"), ""
            ),
            "captured_date": date.today(),
            "captured_at": datetime.utcnow()
        }

        # Validate required fields
        if not cleaned["company_name"] or \
           cleaned["company_name"] == "Unknown Company":
            return None

        return cleaned

    except Exception as e:
        print(Fore.RED +
            f"Error cleaning company record: {e}")
        return None


def clean_company_data(raw_companies):
    """
    Clean all company records.
    Returns list of cleaned company dicts.
    """
    print(Fore.CYAN +
        "\nCleaning company data...")

    cleaned = []
    dropped = 0

    for record in raw_companies:
        result = clean_company_record(record)
        if result:
            cleaned.append(result)
        else:
            dropped += 1

    print(Fore.GREEN +
        f"  [OK] Companies cleaned: {len(cleaned)}")
    if dropped > 0:
        print(Fore.YELLOW +
            f"  [WARN] Companies dropped: {dropped}")

    return cleaned


# ============================================
# SECTION 3: TRENDING REPOS CLEANING
# ============================================

def clean_trending_repo(raw_repo):
    """
    Clean a single trending repository record.
    Returns cleaned dict or None if invalid.
    """
    try:
        repo_name = safe_string(
            raw_repo.get("repo_name"), "")
        owner = safe_string(
            raw_repo.get("owner"), "")

        if not repo_name or not owner:
            return None

        stars = safe_int(raw_repo.get("stars"))
        forks = safe_int(raw_repo.get("forks"))

        # Calculate fork ratio safely
        fork_ratio = (
            round(forks / stars, 4)
            if stars > 0 else 0.0
        )

        cleaned = {
            "repo_name": repo_name,
            "owner": owner,
            "description": safe_string(
                raw_repo.get("description"), ""
            )[:500],
            "language": safe_string(
                raw_repo.get("language"),
                "Unknown"
            ),
            "stars": stars,
            "forks": forks,
            "open_issues": safe_int(
                raw_repo.get("open_issues")
            ),
            "watchers": safe_int(
                raw_repo.get("watchers")
            ),
            "stars_7d": safe_int(
                raw_repo.get("stars_7d")
            ),
            "stars_30d": safe_int(
                raw_repo.get("stars_30d")
            ),
            "fork_ratio": fork_ratio,
            "repo_age_days": safe_int(
                raw_repo.get("repo_age_days")
            ),
            "last_commit_days": safe_int(
                raw_repo.get(
                    "last_commit_days"), 999
            ),
            "topics": safe_string(
                raw_repo.get("topics"), ""
            )[:1000],
            "captured_date": date.today(),
            "captured_at": datetime.utcnow()
        }

        return cleaned

    except Exception as e:
        print(Fore.RED +
            f"Error cleaning repo: {e}")
        return None


def clean_trending_repos(raw_repos):
    """
    Clean all trending repository records.
    Returns list of cleaned repo dicts.
    """
    print(Fore.CYAN +
        "\nCleaning trending repos...")

    cleaned = []
    dropped = 0

    for repo in raw_repos:
        result = clean_trending_repo(repo)
        if result:
            cleaned.append(result)
        else:
            dropped += 1

    print(Fore.GREEN +
        f"  [OK] Repos cleaned: {len(cleaned)}")
    if dropped > 0:
        print(Fore.YELLOW +
            f"  [WARN] Repos dropped: {dropped}")

    return cleaned


# ============================================
# SECTION 4: LANGUAGE DATA CLEANING
# ============================================

def clean_language_data(raw_language_counts):
    """
    Clean and aggregate language statistics.
    Returns list of language trend dicts.
    """
    print(Fore.CYAN +
        "\nCleaning language data...")

    if not raw_language_counts:
        print(Fore.YELLOW +
            "  [WARN] No language data to clean")
        return []

    cleaned = []

    # Sort by count descending
    sorted_langs = sorted(
        raw_language_counts.items(),
        key=lambda x: x[1],
        reverse=True
    )

    for language, count in sorted_langs:
        if count < 2:
            continue

        if not language or language == "Unknown":
            continue

        cleaned.append({
            "language": safe_string(language),
            "repo_count": safe_int(count),
            "total_stars": 0,
            "total_forks": 0,
            "trending_repos": 0,
            "growth_7d_pct": 0.0,
            "growth_30d_pct": 0.0,
            "top_repo": "",
            "captured_date": date.today(),
            "captured_at": datetime.utcnow()
        })

    print(Fore.GREEN +
        f"  [OK] Languages cleaned: {len(cleaned)}")

    return cleaned


# ============================================
# SECTION 5: REPO HEALTH CLEANING
# ============================================

def clean_repo_health(raw_health_records):
    """
    Clean repository health signal records.
    Returns list of cleaned health dicts.
    """
    print(Fore.CYAN +
        "\nCleaning repo health data...")

    cleaned = []
    dropped = 0

    for record in raw_health_records:
        try:
            repo_name = safe_string(
                record.get("repo_name"), "")
            owner = safe_string(
                record.get("owner"), "")

            if not repo_name or not owner:
                dropped += 1
                continue

            cleaned_record = {
                "repo_name": repo_name,
                "owner": owner,
                "company_name": safe_string(
                    record.get("company_name"), ""
                ),
                "has_readme": safe_int(
                    record.get("has_readme")
                ),
                "has_license": safe_int(
                    record.get("has_license")
                ),
                "has_ci": safe_int(
                    record.get("has_ci")
                ),
                "commit_frequency": safe_float(
                    record.get("commit_frequency")
                ),
                "issue_response_days": safe_float(
                    record.get(
                        "issue_response_days"), 30.0
                ),
                "pr_merge_rate_pct": safe_float(
                    record.get("pr_merge_rate_pct")
                ),
                "contributor_count": safe_int(
                    record.get("contributor_count")
                ),
                "release_frequency": safe_float(
                    record.get("release_frequency")
                ),
                "last_release_days": safe_int(
                    record.get(
                        "last_release_days"), 999
                ),
                "captured_date": date.today(),
                "captured_at": datetime.utcnow()
            }

            cleaned.append(cleaned_record)

        except Exception as e:
            print(Fore.RED +
                f"Error cleaning health record: {e}")
            dropped += 1

    print(Fore.GREEN +
        f"  [OK] Health records cleaned: "
        f"{len(cleaned)}")
    if dropped > 0:
        print(Fore.YELLOW +
            f"  [WARN] Health records dropped: {dropped}")

    return cleaned


# ============================================
# SECTION 6: CLEAN ALL DATA
# ============================================

def clean_all(raw_data):
    """
    Clean all collected data.
    Main function called by pipeline.
    Returns complete cleaned data dict.
    """
    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.CYAN + "STARTING DATA CLEANING")
    print(Fore.CYAN + "=" * 60)

    if raw_data is None:
        print(Fore.RED +
            "No raw data to clean!")
        return None

    # Clean each data type
    cleaned_companies = clean_company_data(
        raw_data.get("companies", [])
    )

    cleaned_repos = clean_trending_repos(
        raw_data.get("trending_repos", [])
    )

    cleaned_languages = clean_language_data(
        raw_data.get("language_counts", {})
    )

    # Collect all health records
    all_health = []
    for company in raw_data.get("companies", []):
        health_data = company.get(
            "repo_health_data", [])
        all_health.extend(health_data)

    cleaned_health = clean_repo_health(all_health)

    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.GREEN + "CLEANING COMPLETE")
    print(Fore.GREEN +
        f"  Companies: {len(cleaned_companies)}")
    print(Fore.GREEN +
        f"  Trending repos: {len(cleaned_repos)}")
    print(Fore.GREEN +
        f"  Languages: {len(cleaned_languages)}")
    print(Fore.GREEN +
        f"  Health records: {len(cleaned_health)}")
    print(Fore.CYAN + "=" * 60)

    return {
        "companies": cleaned_companies,
        "trending_repos": cleaned_repos,
        "languages": cleaned_languages,
        "repo_health": cleaned_health,
        "collection_time": raw_data.get(
            "collection_time", datetime.now()
        )
    }


if __name__ == "__main__":
    print(Fore.CYAN +
        "Cleaner module loaded successfully [OK]")
    print(Fore.GREEN +
        "All cleaning functions ready")
