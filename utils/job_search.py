from datetime import datetime, timedelta, timezone

import requests


class JobSearchClient:
    """
    Thin wrapper around the Adzuna Jobs API (https://developer.adzuna.com).
    Requires a free app_id/app_key from an Adzuna developer account.
    """

    BASE_URL = "https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"

    def __init__(self, app_id, app_key, country="in"):
        self.app_id = app_id
        self.app_key = app_key
        self.country = country

    def search_recent_jobs(
        self,
        keywords="",
        location="",
        max_days_old=1,
        results_per_page=30,
        page=1,
    ):
        """
        Queries Adzuna for jobs, sorted newest-first, capped at
        max_days_old days old. Raises requests.HTTPError on failure
        (e.g. bad credentials) so the caller can show a clear message.
        """

        url = self.BASE_URL.format(country=self.country, page=page)

        params = {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "results_per_page": results_per_page,
            "what": keywords,
            "where": location,
            "max_days_old": max_days_old,
            "sort_by": "date",
            "content-type": "application/json",
        }

        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()

        return data.get("results", [])

    def filter_within_last_24_hours(self, jobs, reference_time=None):
        """
        Adzuna's max_days_old is day-granularity, not hour-granularity.
        This narrows results down to strictly the last 24 hours relative
        to reference_time (defaults to now, e.g. resume upload time).
        """

        if reference_time is None:
            reference_time = datetime.now(timezone.utc)

        cutoff = reference_time - timedelta(hours=24)

        recent = []

        for job in jobs:

            created_raw = job.get("created")

            if not created_raw:
                continue

            try:
                created = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
            except ValueError:
                continue

            if created >= cutoff:
                recent.append(job)

        return recent

    def format_job(self, job):

        company = job.get("company", {}) or {}
        location = job.get("location", {}) or {}

        return {
            "title": (job.get("title") or "").strip(),
            "company": company.get("display_name", "Unknown"),
            "location": location.get("display_name", ""),
            "created": job.get("created", ""),
            "url": job.get("redirect_url", ""),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "description": (job.get("description") or "").strip(),
        }