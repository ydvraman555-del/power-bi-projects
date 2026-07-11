# ============================================
# METRIC CALCULATOR
# Calculates all KPI metrics and scores
# ============================================

import os
import sys
import uuid
from datetime import datetime, date
from colorama import Fore, Style, init

init(autoreset=True)

sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from config.settings import (
    ACTIVITY_WEIGHTS,
    HEALTH_WEIGHTS,
    ACTIVITY_THRESHOLDS,
    HEALTH_THRESHOLDS,
    VELOCITY_THRESHOLDS
)


# ============================================
# SECTION 1: HELPER FUNCTIONS
# ============================================

def normalize_score(
    value, min_val, max_val,
    target_min=0, target_max=100
):
    """
    Normalize a value to 0-100 scale.
    Returns normalized float.
    """
    try:
        if max_val == min_val:
            return 50.0
        normalized = (
            (value - min_val) /
            (max_val - min_val)
        ) * (target_max - target_min) + target_min
        return round(
            max(target_min,
                min(target_max, normalized)),
            2
        )
    except Exception:
        return 50.0


def get_activity_status(score):
    """Get activity status label from score."""
    if score >= ACTIVITY_THRESHOLDS["EXCELLENT"]:
        return "EXCELLENT"
    elif score >= ACTIVITY_THRESHOLDS["ACTIVE"]:
        return "ACTIVE"
    elif score >= ACTIVITY_THRESHOLDS["MODERATE"]:
        return "MODERATE"
    return "LOW"


def get_health_status(score):
    """Get health status label from score."""
    if score >= HEALTH_THRESHOLDS["EXCELLENT"]:
        return "EXCELLENT"
    elif score >= HEALTH_THRESHOLDS["GOOD"]:
        return "GOOD"
    elif score >= HEALTH_THRESHOLDS["FAIR"]:
        return "FAIR"
    return "POOR"


def get_velocity_status(velocity):
    """Get velocity status label."""
    if velocity >= VELOCITY_THRESHOLDS["VIRAL"]:
        return "VIRAL"
    elif velocity >= VELOCITY_THRESHOLDS["RISING"]:
        return "RISING"
    elif velocity >= VELOCITY_THRESHOLDS["STABLE"]:
        return "STABLE"
    return "DECLINING"


def get_momentum_status(momentum):
    """Get momentum status label."""
    if momentum >= 10:
        return "SURGING"
    elif momentum >= 5:
        return "GROWING"
    elif momentum >= 0:
        return "STABLE"
    return "DECLINING"


def generate_id():
    """Generate unique ID for each record."""
    return str(uuid.uuid4())


# ============================================
# SECTION 2: ACTIVITY SCORE
# ============================================

def calculate_activity_scores(companies):
    """
    Calculate activity score for each company.
    Normalizes scores across all companies.
    Returns companies with scores added.
    """
    if not companies:
        return companies

    # Calculate raw scores first
    raw_scores = []
    for company in companies:
        raw = (
            company.get(
                "total_commits_30d", 0) *
            ACTIVITY_WEIGHTS["commits_30d"]
        ) + (
            company.get(
                "active_repos_30d", 0) *
            ACTIVITY_WEIGHTS["active_repos_30d"]
        ) + (
            company.get(
                "total_contributors", 0) *
            ACTIVITY_WEIGHTS["total_contributors"]
        ) + (
            company.get(
                "merged_prs_30d", 0) *
            ACTIVITY_WEIGHTS["merged_prs_30d"]
        ) + (
            company.get(
                "closed_issues_30d", 0) *
            ACTIVITY_WEIGHTS["closed_issues_30d"]
        )
        raw_scores.append(raw)

    # Normalize to 0-100
    min_score = min(raw_scores) if raw_scores else 0
    max_score = max(raw_scores) if raw_scores else 1

    for i, company in enumerate(companies):
        score = normalize_score(
            raw_scores[i], min_score, max_score)
        company["activity_score"] = score
        company["activity_status"] = (
            get_activity_status(score)
        )

    return companies


# ============================================
# SECTION 3: HEALTH SCORE
# ============================================

def calculate_repo_health_scores(health_records):
    """
    Calculate health score for each repository.
    Returns health records with scores added.
    """
    if not health_records:
        return health_records

    for record in health_records:
        try:
            # README score
            readme_score = (
                record.get("has_readme", 0) *
                HEALTH_WEIGHTS["has_readme"]
            )

            # License score
            license_score = (
                record.get("has_license", 0) *
                HEALTH_WEIGHTS["has_license"]
            )

            # CI score
            ci_score = (
                record.get("has_ci", 0) *
                HEALTH_WEIGHTS["has_ci"]
            )

            # Commit frequency score
            commit_freq = record.get(
                "commit_frequency", 0)
            commit_score = (
                min(commit_freq, 10) / 10 *
                HEALTH_WEIGHTS["commit_frequency"]
            )

            # Issue response score
            issue_days = record.get(
                "issue_response_days", 30)
            issue_score = (
                max(0, 30 - issue_days) / 30 *
                HEALTH_WEIGHTS["issue_response"]
            )

            # Contributor score
            contributors = record.get(
                "contributor_count", 0)
            contrib_score = (
                min(contributors, 20) / 20 *
                HEALTH_WEIGHTS["contributors"]
            )

            # Total health score
            total_score = round(
                readme_score +
                license_score +
                ci_score +
                commit_score +
                issue_score +
                contrib_score,
                2
            )

            record["health_score"] = total_score
            record["health_status"] = (
                get_health_status(total_score)
            )

        except Exception as e:
            record["health_score"] = 0.0
            record["health_status"] = "POOR"

    return health_records


# ============================================
# SECTION 4: STAR VELOCITY
# ============================================

def calculate_star_velocity(trending_repos):
    """
    Calculate star velocity for trending repos.
    Returns repos with velocity metrics added.
    """
    if not trending_repos:
        return trending_repos

    for repo in trending_repos:
        try:
            stars = repo.get("stars", 0)
            stars_7d = repo.get("stars_7d", 0)

            # Calculate velocity percentage
            velocity = (
                round(
                    (stars_7d / stars) * 100, 4
                )
                if stars > 0 else 0.0
            )

            repo["star_velocity"] = velocity
            repo["velocity_status"] = (
                get_velocity_status(velocity)
            )

        except Exception as e:
            repo["star_velocity"] = 0.0
            repo["velocity_status"] = "STABLE"

    return trending_repos


# ============================================
# SECTION 5: LANGUAGE MOMENTUM
# ============================================

def calculate_language_momentum(languages):
    """
    Calculate momentum score for each language.
    Returns languages with momentum added.
    """
    if not languages:
        return languages

    # Get total repos for percentage calc
    total_repos = sum(
        lang.get("repo_count", 0)
        for lang in languages
    )

    for lang in languages:
        try:
            repo_count = lang.get("repo_count", 0)

            # Simple momentum based on repo share
            share_pct = (
                (repo_count / total_repos) * 100
                if total_repos > 0 else 0
            )

            # Momentum score 0-100
            momentum = min(share_pct * 10, 100)

            lang["momentum_score"] = round(
                momentum, 2)
            lang["momentum_status"] = (
                get_momentum_status(
                    lang.get("growth_7d_pct", 0)
                )
            )

        except Exception as e:
            lang["momentum_score"] = 0.0
            lang["momentum_status"] = "STABLE"

    return languages


# ============================================
# SECTION 6: ENGINEERING MATURITY
# ============================================

def calculate_engineering_maturity(
    company, health_records
):
    """
    Calculate engineering maturity index.
    Combines repo health, PR culture, 
    issue management.
    Returns maturity score 0-100.
    """
    try:
        # Get health records for this company
        company_health = [
            h for h in health_records
            if h.get("company_name") ==
            company.get("company_name")
        ]

        if not company_health:
            return 50.0

        # Average health score
        avg_health = (
            sum(
                h.get("health_score", 0)
                for h in company_health
            ) / len(company_health)
        )

        # PR merge rate
        open_prs = company.get("open_prs", 0)
        merged_prs = company.get(
            "merged_prs_30d", 0)
        total_prs = open_prs + merged_prs
        pr_rate = (
            (merged_prs / total_prs) * 100
            if total_prs > 0 else 50.0
        )

        # Issue close speed score
        avg_close_days = company.get(
            "avg_issue_close_days", 30)
        if avg_close_days < 2:
            issue_speed = 100
        elif avg_close_days < 7:
            issue_speed = 80
        elif avg_close_days < 30:
            issue_speed = 60
        else:
            issue_speed = 30

        # Release frequency score
        avg_release_days = (
            sum(
                h.get("last_release_days", 999)
                for h in company_health
            ) / len(company_health)
        )
        if avg_release_days < 7:
            release_score = 100
        elif avg_release_days < 30:
            release_score = 75
        elif avg_release_days < 90:
            release_score = 50
        else:
            release_score = 25

        # Combined maturity score
        maturity = (
            (avg_health * 0.40) +
            (pr_rate * 0.30) +
            (issue_speed * 0.20) +
            (release_score * 0.10)
        )

        return round(min(100, maturity), 2)

    except Exception as e:
        return 50.0


# ============================================
# SECTION 7: INDIA ECOSYSTEM RANKING
# ============================================

def calculate_india_rankings(
    companies, all_companies
):
    """
    Calculate global rank for Indian companies.
    Ranks based on activity score.
    Returns dict of company: rank.
    """
    # Sort all companies by activity score
    sorted_companies = sorted(
        all_companies,
        key=lambda x: x.get(
            "activity_score", 0),
        reverse=True
    )

    # Get ranks
    ranks = {}
    for i, company in enumerate(
            sorted_companies):
        ranks[company["company_name"]] = i + 1

    return ranks


# ============================================
# SECTION 8: DAILY SNAPSHOT
# ============================================

def calculate_daily_snapshot(
    companies, trending_repos, languages
):
    """
    Calculate daily summary snapshot.
    Returns single dict with day's metrics.
    """
    try:
        # Total commits today
        total_commits = sum(
            c.get("total_commits_30d", 0)
            for c in companies
        )

        # Total PRs merged
        total_prs = sum(
            c.get("merged_prs_30d", 0)
            for c in companies
        )

        # Total issues closed
        total_issues = sum(
            c.get("closed_issues_30d", 0)
            for c in companies
        )

        # Top language today
        lang_counts = {}
        for company in companies:
            lang = company.get(
                "top_language", "Unknown")
            if lang != "Unknown":
                lang_counts[lang] = (
                    lang_counts.get(lang, 0) + 1
                )

        top_language = (
            max(lang_counts,
                key=lang_counts.get)
            if lang_counts else "Unknown"
        )

        # Most active company
        most_active = max(
            companies,
            key=lambda x: x.get(
                "activity_score", 0)
        ) if companies else {}

        # Fastest growing repo
        fastest_repo = (
            trending_repos[0]["repo_name"]
            if trending_repos else ""
        )

        # Global activity index
        avg_activity = (
            sum(
                c.get("activity_score", 0)
                for c in companies
            ) / len(companies)
            if companies else 0
        )

        # India activity index
        india_companies = [
            c for c in companies
            if c.get("category") == "indian_tech"
        ]
        india_activity = (
            sum(
                c.get("activity_score", 0)
                for c in india_companies
            ) / len(india_companies)
            if india_companies else 0
        )

        return {
            "snapshot_date": date.today(),
            "total_orgs_tracked": len(companies),
            "total_repos_tracked": sum(
                c.get("total_repos", 0)
                for c in companies
            ),
            "total_commits_today": total_commits,
            "total_prs_merged_today": total_prs,
            "total_issues_closed_today": (
                total_issues
            ),
            "top_language_today": top_language,
            "most_active_company": most_active.get(
                "company_name", ""
            ),
            "fastest_growing_repo": fastest_repo,
            "new_trending_repos": len(
                trending_repos
            ),
            "global_activity_index": round(
                avg_activity, 2
            ),
            "india_activity_index": round(
                india_activity, 2
            ),
            "captured_at": datetime.utcnow()
        }

    except Exception as e:
        print(Fore.RED +
            f"Snapshot calculation error: {e}")
        return None


# ============================================
# SECTION 9: INDIA ECOSYSTEM DATA
# ============================================

def build_india_ecosystem_data(
    companies, global_ranks
):
    """
    Build India ecosystem records.
    Returns list of India ecosystem dicts.
    """
    india_data = []

    india_companies = [
        c for c in companies
        if c.get("category") == "indian_tech"
    ]

    for company in india_companies:
        name = company.get("company_name", "")

        india_data.append({
            "org_name": name,
            "org_type": "startup",
            "total_repos": company.get(
                "total_repos", 0),
            "total_stars": company.get(
                "total_stars", 0),
            "top_language": company.get(
                "top_language", "Unknown"),
            "contributors_count": company.get(
                "total_contributors", 0),
            "most_popular_repo": company.get(
                "most_starred_repo", ""),
            "activity_score": company.get(
                "activity_score", 0.0),
            "global_rank": global_ranks.get(
                name, 999),
            "captured_date": date.today(),
            "captured_at": datetime.utcnow()
        })

    return india_data


# ============================================
# SECTION 10: ADD UNIQUE IDS
# ============================================

def add_unique_ids(records):
    """
    Add unique ID to each record.
    BigQuery needs unique IDs.
    Returns records with IDs added.
    """
    for record in records:
        record["id"] = generate_id()
    return records


# ============================================
# SECTION 11: CALCULATE ALL METRICS
# ============================================

def calculate_all_metrics(cleaned_data):
    """
    Calculate all metrics for all data.
    Main function called by pipeline.
    Returns fully enriched data dict.
    """
    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.CYAN + "CALCULATING ALL METRICS")
    print(Fore.CYAN + "=" * 60)

    if cleaned_data is None:
        print(Fore.RED +
            "No cleaned data to calculate!")
        return None

    companies = cleaned_data.get(
        "companies", [])
    trending_repos = cleaned_data.get(
        "trending_repos", [])
    languages = cleaned_data.get(
        "languages", [])
    health_records = cleaned_data.get(
        "repo_health", [])

    # Step 1: Activity scores
    print(Fore.CYAN +
        "Calculating activity scores...")
    companies = calculate_activity_scores(
        companies)
    print(Fore.GREEN +
        f"  [OK] Activity scores calculated")

    # Step 2: Engineering maturity
    print(Fore.CYAN +
        "Calculating engineering maturity...")
    for company in companies:
        maturity = calculate_engineering_maturity(
            company, health_records)
        company["engineering_maturity"] = maturity
    print(Fore.GREEN +
        f"  [OK] Engineering maturity calculated")

    # Step 3: Repo health scores
    print(Fore.CYAN +
        "Calculating repo health scores...")
    health_records = calculate_repo_health_scores(
        health_records)
    print(Fore.GREEN +
        f"  [OK] Health scores calculated")

    # Step 4: Star velocity
    print(Fore.CYAN +
        "Calculating star velocity...")
    trending_repos = calculate_star_velocity(
        trending_repos)
    print(Fore.GREEN +
        f"  [OK] Star velocity calculated")

    # Step 5: Language momentum
    print(Fore.CYAN +
        "Calculating language momentum...")
    languages = calculate_language_momentum(
        languages)
    print(Fore.GREEN +
        f"  [OK] Language momentum calculated")

    # Step 6: India rankings
    print(Fore.CYAN +
        "Calculating India global rankings...")
    global_ranks = calculate_india_rankings(
        companies, companies)
    print(Fore.GREEN +
        f"  [OK] Rankings calculated")

    # Step 7: Daily snapshot
    print(Fore.CYAN +
        "Calculating daily snapshot...")
    snapshot = calculate_daily_snapshot(
        companies, trending_repos, languages)
    print(Fore.GREEN +
        f"  [OK] Daily snapshot calculated")

    # Step 8: India ecosystem
    print(Fore.CYAN +
        "Building India ecosystem data...")
    india_ecosystem = build_india_ecosystem_data(
        companies, global_ranks)
    print(Fore.GREEN +
        f"  [OK] India ecosystem built")

    # Step 9: Add unique IDs to all records
    print(Fore.CYAN + "Adding unique IDs...")
    companies = add_unique_ids(companies)
    trending_repos = add_unique_ids(trending_repos)
    languages = add_unique_ids(languages)
    health_records = add_unique_ids(health_records)
    india_ecosystem = add_unique_ids(
        india_ecosystem)
    if snapshot:
        snapshot["id"] = generate_id()
    print(Fore.GREEN +
        f"  [OK] Unique IDs added")

    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.GREEN + "ALL METRICS CALCULATED")
    print(Fore.GREEN +
        f"  Companies: {len(companies)}")
    print(Fore.GREEN +
        f"  Trending repos: {len(trending_repos)}")
    print(Fore.GREEN +
        f"  Languages: {len(languages)}")
    print(Fore.GREEN +
        f"  Health records: {len(health_records)}")
    print(Fore.GREEN +
        f"  India ecosystem: "
        f"{len(india_ecosystem)}")
    print(Fore.GREEN +
        f"  Daily snapshot: "
        f"{'Ready' if snapshot else 'Failed'}")
    print(Fore.CYAN + "=" * 60)

    return {
        "companies": companies,
        "trending_repos": trending_repos,
        "languages": languages,
        "repo_health": health_records,
        "india_ecosystem": india_ecosystem,
        "daily_snapshot": snapshot
    }


if __name__ == "__main__":
    print(Fore.CYAN +
        "Calculator module loaded successfully [OK]")
    print(Fore.GREEN +
        "All metric functions ready")
