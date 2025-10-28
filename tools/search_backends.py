"""Job search backends."""
from typing import List, Dict, Optional


class BackendError(Exception):
    pass


class SerpAPISearcher:
    """Search jobs using SerpAPI."""

    def __init__(self, api_key: Optional[str] = None):
        try:
            from serpapi import GoogleSearch  # type: ignore
        except Exception as e:
            raise BackendError(
                "serpapi package is required for SerpAPISearcher. Install via `pip install serpapi`"
            )
        self.GoogleSearch = GoogleSearch
        self.api_key = api_key

    def search_jobs(self, query: str, location: Optional[str] = None, num_results: int = 100) -> List[Dict]:
        params = {"engine": "google_jobs", "q": query, "api_key": self.api_key}
        if location:
            params["location"] = location

        res = self.GoogleSearch(params).get_dict()
        jobs = []
        for job in res.get("jobs_results", []) or []:
            jobs.append(
                {
                    "title": job.get("title"),
                    "company": job.get("company_name"),
                    "description": job.get("description"),
                    "location": job.get("location"),
                    "salary": job.get("detected_extensions", {}).get("salary") or job.get("salary"),
                    "date_posted": job.get("detected_extensions", {}).get("posted_at") or job.get("posted_at"),
                    "job_url": job.get("share_link") or job.get("link"),
                    "raw": job,
                }
            )
            if len(jobs) >= num_results:
                break

        return jobs


class MockSearcher:
    """Mock searcher for testing."""

    def __init__(self, data: Optional[List[Dict]] = None):
        self._data = data or [
            {
                "title": "Junior Python Developer",
                "company": "Example Co",
                "description": "Entry-level Python backend",
                "location": "Remote",
                "salary": "80000",
                "date_posted": "3 days ago",
            },
            {
                "title": "Senior ML Engineer",
                "company": "AI Labs",
                "description": "Work on models, PyTorch, and data pipelines",
                "location": "San Francisco, CA",
                "salary": "180k",
                "date_posted": "1 day ago",
            },
        ]

    def search_jobs(self, query: str, location: Optional[str] = None, num_results: int = 10) -> List[Dict]:
        q = query.lower()
        out = [j for j in self._data if q in (j.get("title", "") + j.get("description", "")).lower()]
        return out[:num_results] if out else self._data[:num_results]

