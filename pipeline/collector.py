# ============================================
# GITHUB API COLLECTOR
# Fetches live data from GitHub REST API
# ============================================

import os
import sys
import time
import requests
import concurrent.futures
import threading
from datetime import datetime, timedelta
from colorama import Fore, Back, Style, init

# Initialize colorama
init(autoreset=True)

# Thread-safe print override to prevent concurrent console prints from overlapping
_print_lock = threading.Lock()
_original_print = print

def print(*args, **kwargs):
    with _print_lock:
        _original_print(*args, **kwargs)

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from config.config import GITHUB_TOKEN
from config.settings import (
    COMPANIES,
    MAX_REPOS_PER_ORG,
    TRENDING_REPOS_COUNT,
    DAYS_FOR_ACTIVE_CHECK,
    API_RETRY_ATTEMPTS,
    API_RETRY_DELAY,
    API_SLEEP_BETWEEN_CALLS
)

# ============================================
# SECTION 1: API SETUP
# ============================================

# API headers with authentication
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

BASE_URL = "https://api.github.com"


def check_rate_limit():
    """
    Check remaining API rate limit.
    Prints warning if running low.
    Returns remaining calls count.
    """
    try:
        response = requests.get(
            f"{BASE_URL}/rate_limit",
            headers=HEADERS,
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            remaining = (
                data["rate"]["remaining"]
            )
            limit = data["rate"]["limit"]
            reset_time = datetime.fromtimestamp(
                data["rate"]["reset"]
            )

            if remaining < 100:
                print(Fore.RED + 
                    f"[WARN] Only {remaining} "
                    f"API calls remaining!")
                print(Fore.YELLOW + 
                    f"   Resets at: {reset_time}")
            else:
                print(Fore.GREEN + 
                    f"API Rate Limit: "
                    f"{remaining}/{limit} remaining")

            return remaining
        return 0

    except Exception as e:
        print(Fore.RED + 
            f"Rate limit check failed: {e}")
        return 0


def make_api_call(url, params=None):
    """
    Make a single GitHub API call.
    Retries on failure.
    Returns response data or None.
    """
    for attempt in range(API_RETRY_ATTEMPTS):
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                params=params,
                timeout=15
            )

            # Rate limit hit
            if response.status_code == 403:
                print(Fore.RED + 
                    "Rate limit hit. Waiting 60s...")
                time.sleep(60)
                continue

            # Not found
            if response.status_code == 404:
                print(Fore.YELLOW + 
                    f"Not found: {url}")
                return None

            # Success
            if response.status_code == 200:
                time.sleep(API_SLEEP_BETWEEN_CALLS)
                return response.json()

            # Other error
            print(Fore.YELLOW + 
                f"API returned {response.status_code}"
                f" for {url}")
            return None

        except requests.exceptions.Timeout:
            print(Fore.YELLOW + 
                f"Timeout on attempt "
                f"{attempt + 1}/{API_RETRY_ATTEMPTS}")
            if attempt < API_RETRY_ATTEMPTS - 1:
                time.sleep(API_RETRY_DELAY)

        except requests.exceptions.ConnectionError:
            print(Fore.RED + 
                "Connection error. Check internet.")
            time.sleep(API_RETRY_DELAY)

        except Exception as e:
            print(Fore.RED + 
                f"API call error: {e}")
            time.sleep(API_RETRY_DELAY)

    print(Fore.RED + 
        f"All {API_RETRY_ATTEMPTS} attempts "
        f"failed for: {url}")
    return None


# ============================================
# SECTION 2: ORGANIZATION DATA
# ============================================

def fetch_org_data(org_name):
    """
    Fetch basic organization information.
    Returns dict or None if org not found.
    """
    url = f"{BASE_URL}/orgs/{org_name}"
    data = make_api_call(url)

    if data is None:
        return None

    return {
        "org_name": org_name,
        "public_repos": data.get(
            "public_repos", 0),
        "followers": data.get("followers", 0),
        "created_at": data.get("created_at", ""),
        "description": data.get("description", ""),
        "location": data.get("location", ""),
        "blog": data.get("blog", ""),
        "email": data.get("email", "")
    }


def fetch_org_repos(org_name):
    """
    Fetch all public repositories for an org.
    Returns list of repo dicts.
    """
    repos = []
    page = 1

    while len(repos) < MAX_REPOS_PER_ORG:
        url = f"{BASE_URL}/orgs/{org_name}/repos"
        params = {
            "type": "public",
            "sort": "stars",
            "direction": "desc",
            "per_page": 100,
            "page": page
        }

        data = make_api_call(url, params)

        if data is None or len(data) == 0:
            break

        for repo in data:
            repos.append({
                "name": repo.get("name", ""),
                "full_name": repo.get(
                    "full_name", ""),
                "description": repo.get(
                    "description", "") or "",
                "stars": repo.get(
                    "stargazers_count", 0),
                "forks": repo.get(
                    "forks_count", 0),
                "language": repo.get(
                    "language", "") or "Unknown",
                "open_issues": repo.get(
                    "open_issues_count", 0),
                "watchers": repo.get(
                    "watchers_count", 0),
                "size": repo.get("size", 0),
                "pushed_at": repo.get(
                    "pushed_at", ""),
                "created_at": repo.get(
                    "created_at", ""),
                "topics": repo.get("topics", []),
                "has_wiki": repo.get(
                    "has_wiki", False),
                "is_fork": repo.get("fork", False),
                "default_branch": repo.get(
                    "default_branch", "main")
            })

        if len(data) < 100:
            break

        page += 1

    return repos[:MAX_REPOS_PER_ORG]


def fetch_repo_commits(owner, repo_name):
    """
    Count commits in last 30 days.
    Returns integer count.
    """
    since_date = (
        datetime.now() - timedelta(
            days=DAYS_FOR_ACTIVE_CHECK)
    ).isoformat() + "Z"

    url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/commits"
    )
    params = {
        "since": since_date,
        "per_page": 100
    }

    data = make_api_call(url, params)

    if data is None:
        return 0

    return len(data)


def fetch_repo_pulls(owner, repo_name):
    """
    Fetch open and recently merged PRs.
    Returns dict with open and merged counts.
    """
    # Open PRs
    url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/pulls"
    )
    params = {
        "state": "open",
        "per_page": 100
    }
    open_data = make_api_call(url, params)
    open_count = len(open_data) if open_data else 0

    # Merged PRs (closed in last 30 days)
    params["state"] = "closed"
    closed_data = make_api_call(url, params)
    merged_count = 0

    if closed_data:
        since_date = (
            datetime.now() - timedelta(
                days=DAYS_FOR_ACTIVE_CHECK)
        )
        for pr in closed_data:
            if pr.get("merged_at"):
                try:
                    merged_at = datetime.strptime(
                        pr["merged_at"],
                        "%Y-%m-%dT%H:%M:%SZ"
                    )
                    if merged_at > since_date:
                        merged_count += 1
                except Exception:
                    pass

    return {
        "open_prs": open_count,
        "merged_prs_30d": merged_count
    }


def fetch_repo_issues(owner, repo_name):
    """
    Fetch open and recently closed issues.
    Returns dict with open and closed counts.
    """
    # Open issues
    url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/issues"
    )
    params = {
        "state": "open",
        "per_page": 100
    }
    open_data = make_api_call(url, params)

    # Filter out PRs (GitHub includes PRs in issues)
    open_count = 0
    if open_data:
        for issue in open_data:
            if "pull_request" not in issue:
                open_count += 1

    # Closed issues in last 30 days
    since_date = (
        datetime.now() - timedelta(
            days=DAYS_FOR_ACTIVE_CHECK)
    ).isoformat() + "Z"

    params["state"] = "closed"
    params["since"] = since_date
    closed_data = make_api_call(url, params)

    closed_count = 0
    if closed_data:
        for issue in closed_data:
            if "pull_request" not in issue:
                closed_count += 1

    return {
        "open_issues": open_count,
        "closed_issues_30d": closed_count
    }


def fetch_repo_languages(owner, repo_name):
    """
    Fetch language breakdown for a repository.
    Returns dict of language: bytes.
    """
    url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/languages"
    )
    data = make_api_call(url)

    if data is None or len(data) == 0:
        return {"Unknown": 0}

    return data


def fetch_repo_health_signals(owner, repo_name):
    """
    Check repository health indicators.
    Returns dict with health signal booleans.
    """
    signals = {
        "has_readme": 0,
        "has_license": 0,
        "has_ci": 0,
        "contributor_count": 0,
        "release_count": 0,
        "last_release_days": 999
    }

    # Check README
    readme_url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/readme"
    )
    readme = make_api_call(readme_url)
    signals["has_readme"] = 1 if readme else 0

    # Check License
    license_url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/license"
    )
    license_data = make_api_call(license_url)
    signals["has_license"] = (
        1 if license_data else 0
    )

    # Check CI (GitHub Actions)
    ci_url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/actions/workflows"
    )
    ci_data = make_api_call(ci_url)
    if ci_data and ci_data.get(
            "total_count", 0) > 0:
        signals["has_ci"] = 1

    # Get contributors count
    contributors_url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/contributors"
    )
    params = {"per_page": 100, "anon": "false"}
    contributors = make_api_call(
        contributors_url, params)
    if contributors:
        signals["contributor_count"] = (
            len(contributors)
        )

    # Get latest release
    releases_url = (
        f"{BASE_URL}/repos/{owner}"
        f"/{repo_name}/releases/latest"
    )
    release = make_api_call(releases_url)
    if release and release.get("published_at"):
        try:
            published = datetime.strptime(
                release["published_at"],
                "%Y-%m-%dT%H:%M:%SZ"
            )
            signals["last_release_days"] = (
                datetime.now() - published
            ).days
            signals["release_count"] = 1
        except Exception:
            pass

    return signals


# ============================================
# SECTION 3: TRENDING REPOSITORIES
# ============================================

def fetch_trending_repos():
    """
    Fetch currently trending repositories.
    Returns list of trending repo dicts.
    """
    print(Fore.CYAN + 
        "\nFetching trending repositories...")

    # Get repos with most stars pushed recently
    thirty_days_ago = (
        datetime.now() - timedelta(days=30)
    ).strftime("%Y-%m-%d")

    url = f"{BASE_URL}/search/repositories"
    params = {
        "q": (
            f"stars:>1000 "
            f"pushed:>{thirty_days_ago}"
        ),
        "sort": "stars",
        "order": "desc",
        "per_page": TRENDING_REPOS_COUNT
    }

    data = make_api_call(url, params)

    if data is None or "items" not in data:
        print(Fore.RED + 
            "Failed to fetch trending repos")
        return []

    trending = []
    for repo in data["items"]:
        # Calculate repo age in days
        try:
            created = datetime.strptime(
                repo.get("created_at", ""),
                "%Y-%m-%dT%H:%M:%SZ"
            )
            repo_age_days = (
                datetime.now() - created
            ).days
        except Exception:
            repo_age_days = 0

        # Calculate days since last commit
        try:
            pushed = datetime.strptime(
                repo.get("pushed_at", ""),
                "%Y-%m-%dT%H:%M:%SZ"
            )
            last_commit_days = (
                datetime.now() - pushed
            ).days
        except Exception:
            last_commit_days = 999

        # Calculate fork ratio
        stars = repo.get("stargazers_count", 1)
        forks = repo.get("forks_count", 0)
        fork_ratio = (
            round(forks / stars, 3)
            if stars > 0 else 0
        )

        trending.append({
            "repo_name": repo.get("name", ""),
            "owner": repo.get(
                "owner", {}).get("login", ""),
            "description": (
                repo.get("description", "") or ""
            ),
            "language": (
                repo.get("language", "") 
                or "Unknown"
            ),
            "stars": stars,
            "forks": forks,
            "open_issues": repo.get(
                "open_issues_count", 0),
            "watchers": repo.get(
                "watchers_count", 0),
            "stars_7d": 0,
            "stars_30d": 0,
            "fork_ratio": fork_ratio,
            "repo_age_days": repo_age_days,
            "last_commit_days": last_commit_days,
            "topics": ",".join(
                repo.get("topics", [])
            )
        })

    print(Fore.GREEN + 
        f"Fetched {len(trending)} "
        f"trending repositories")
    return trending


# ============================================
# SECTION 4: MAIN COLLECTION FUNCTION
# ============================================

def fetch_single_company_data(company, index, total):
    """
    Fetch complete data for a single company.
    Designed to run in a separate thread.
    Returns (company_data, company_languages) or None on failure.
    """
    name = company["name"]
    org = company["org"]
    category = company["category"]

    print(Fore.CYAN + 
        f"  [START] Fetching {name} ({org})...")

    try:
        # Fetch org basic data
        org_data = fetch_org_data(org)
        if org_data is None:
            print(Fore.YELLOW + 
                f"  [WARN] Org not found: {org} - Skipping")
            return None

        # Fetch repos
        repos = fetch_org_repos(org)
        if not repos:
            print(Fore.YELLOW + 
                f"  [WARN] No repos found for {name}")
            return None

        # Get top 5 repos for detailed stats
        top_repos = sorted(
            repos,
            key=lambda x: x["stars"],
            reverse=True
        )[:5]

        # Collect detailed stats for top repos
        total_commits_30d = 0
        total_open_prs = 0
        total_merged_prs = 0
        total_open_issues = 0
        total_closed_issues = 0
        all_repo_health = []
        company_languages = {}

        for repo in top_repos:
            repo_name = repo["name"]

            # Commits
            commits = fetch_repo_commits(
                org, repo_name)
            total_commits_30d += commits

            # PRs
            prs = fetch_repo_pulls(
                org, repo_name)
            total_open_prs += prs["open_prs"]
            total_merged_prs += prs["merged_prs_30d"]

            # Issues
            issues = fetch_repo_issues(
                org, repo_name)
            total_open_issues += issues["open_issues"]
            total_closed_issues += issues["closed_issues_30d"]

            # Health signals
            health = fetch_repo_health_signals(
                org, repo_name)
            health["repo_name"] = repo_name
            health["owner"] = org
            health["company_name"] = name
            health["stars"] = repo["stars"]
            all_repo_health.append(health)

            # Languages
            langs = fetch_repo_languages(
                org, repo_name)
            for lang in langs.keys():
                company_languages[lang] = company_languages.get(lang, 0) + 1

        # Calculate active repos
        active_repos = sum(
            1 for r in repos
            if r.get("pushed_at") and
            (datetime.now() - datetime.strptime(
                r["pushed_at"],
                "%Y-%m-%dT%H:%M:%SZ"
            )).days <= DAYS_FOR_ACTIVE_CHECK
        )

        # Get most starred repo
        most_starred = (
            top_repos[0]["name"]
            if top_repos else ""
        )

        # Get newest repo
        newest = sorted(
            repos,
            key=lambda x: x.get(
                "created_at", ""),
            reverse=True
        )
        newest_repo = (
            newest[0]["name"]
            if newest else ""
        )

        # Get top language
        lang_counts = {}
        for repo in repos:
            lang = repo.get(
                "language", "Unknown")
            if lang and lang != "Unknown":
                lang_counts[lang] = (
                    lang_counts.get(lang, 0) + 1
                )

        top_language = (
            max(lang_counts,
                key=lang_counts.get)
            if lang_counts else "Unknown"
        )

        # Calculate total stars and forks
        total_stars = sum(
            r["stars"] for r in repos)
        total_forks = sum(
            r["forks"] for r in repos)

        # Build company data dict
        company_data = {
            "company_name": name,
            "github_org": org,
            "category": category,
            "total_repos": len(repos),
            "total_stars": total_stars,
            "total_forks": total_forks,
            "active_repos_30d": active_repos,
            "total_commits_30d": total_commits_30d,
            "open_issues": total_open_issues,
            "closed_issues_30d": total_closed_issues,
            "open_prs": total_open_prs,
            "merged_prs_30d": total_merged_prs,
            "total_contributors": sum(
                h.get("contributor_count", 0)
                for h in all_repo_health
            ),
            "top_language": top_language,
            "avg_issue_close_days": 0.0,
            "newest_repo": newest_repo,
            "most_starred_repo": most_starred,
            "repo_health_data": all_repo_health
        }

        print(Fore.GREEN + 
            f"  [OK] {name} complete - "
            f"{len(repos)} repos, "
            f"{total_commits_30d} commits, "
            f"{total_stars:,} stars")

        return company_data, company_languages

    except Exception as e:
        print(Fore.RED + 
            f"  [FAIL] Error processing "
            f"{name}: {e}")
        return None


def fetch_all_companies_data():
    """
    Fetch complete data for all companies.
    Main function called by pipeline.
    Uses ThreadPoolExecutor to run tasks in parallel.
    Returns dict with all collected data.
    """
    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.CYAN + 
        "STARTING GITHUB DATA COLLECTION (PARALLEL)")
    print(Fore.CYAN + "=" * 60)

    # Check rate limit first
    remaining = check_rate_limit()
    if remaining < 200:
        print(Fore.RED + 
            "Not enough API calls remaining!")
        print(Fore.YELLOW + 
            "Wait for rate limit reset "
            "and try again.")
        return None

    # Get all companies in one list
    all_companies = []
    for category, companies in COMPANIES.items():
        for company in companies:
            company["category"] = category
            all_companies.append(company)

    total = len(all_companies)
    all_company_data = []
    all_languages = {}

    max_workers = min(8, len(all_companies))
    print(Fore.CYAN + f"Starting parallel fetch with {max_workers} threads...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = {
            executor.submit(fetch_single_company_data, company, i + 1, total): company
            for i, company in enumerate(all_companies)
        }

        # Gather results as they complete
        for future in concurrent.futures.as_completed(futures):
            company = futures[future]
            try:
                result = future.result()
                if result:
                    company_data, company_languages = result
                    all_company_data.append(company_data)
                    
                    # Merge language counts safely on main thread
                    for lang, count in company_languages.items():
                        all_languages[lang] = all_languages.get(lang, 0) + count
            except Exception as e:
                print(Fore.RED + f"  [ERROR] Thread failed for {company['name']}: {e}")

    # Fetch trending repos
    trending_repos = fetch_trending_repos()

    print(Fore.CYAN + "\n" + "=" * 60)
    print(Fore.GREEN + 
        f"DATA COLLECTION COMPLETE")
    print(Fore.GREEN + 
        f"Companies collected: "
        f"{len(all_company_data)}/{total}")
    print(Fore.GREEN + 
        f"Trending repos: {len(trending_repos)}")
    print(Fore.CYAN + "=" * 60)

    return {
        "companies": all_company_data,
        "trending_repos": trending_repos,
        "language_counts": all_languages,
        "collection_time": datetime.now()
    }


# ============================================
# SECTION 5: TEST IF CALLED DIRECTLY
# ============================================

if __name__ == "__main__":
    print(Fore.CYAN + 
        "Testing collector with ONE company...")
    print(Fore.CYAN + 
        "(Full run tests Google only)")

    # Check rate limit
    check_rate_limit()

    # Test with just Google
    test_org = "google"
    print(Fore.CYAN + 
        f"\nFetching org data for: {test_org}")

    org_data = fetch_org_data(test_org)
    if org_data:
        print(Fore.GREEN + 
            f"[OK] Org data fetched successfully")
        print(Fore.GREEN + 
            f"   Repos: {org_data['public_repos']}")
    else:
        print(Fore.RED + 
            "[FAIL] Failed to fetch org data")

    # Test trending repos
    print(Fore.CYAN + 
        "\nTesting trending repos fetch...")
    trending = fetch_trending_repos()
    if trending:
        print(Fore.GREEN + 
            f"[OK] Fetched {len(trending)} "
            f"trending repos")
        print(Fore.GREEN + 
            f"   Top repo: "
            f"{trending[0]['repo_name']} "
            f"({trending[0]['stars']:,} stars)")
    else:
        print(Fore.RED + 
            "[FAIL] Failed to fetch trending repos")

    print(Fore.GREEN + 
        "\n[OK] Collector test complete!")
    print(Fore.YELLOW + 
        "Run main.py for full pipeline")
