"""Job filtering utilities."""
from typing import List, Dict, Optional
import re
from datetime import datetime, timedelta


def parse_job_date(date_str):
    """Parse various date formats from job postings."""
    if not date_str:
        return None
    
    date_str = str(date_str).lower().strip()
    now = datetime.now()
    
    # Handle relative dates like "2 days ago", "1 week ago"
    if 'ago' in date_str:
        if 'hour' in date_str or 'hr' in date_str:
            hours = int(re.search(r'(\d+)', date_str).group(1)) if re.search(r'(\d+)', date_str) else 1
            return now - timedelta(hours=hours)
        elif 'day' in date_str:
            days = int(re.search(r'(\d+)', date_str).group(1)) if re.search(r'(\d+)', date_str) else 1
            return now - timedelta(days=days)
        elif 'week' in date_str:
            weeks = int(re.search(r'(\d+)', date_str).group(1)) if re.search(r'(\d+)', date_str) else 1
            return now - timedelta(weeks=weeks)
        elif 'month' in date_str:
            months = int(re.search(r'(\d+)', date_str).group(1)) if re.search(r'(\d+)', date_str) else 1
            return now - timedelta(days=months*30)
    
    # Try parsing common date formats
    for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%B %d, %Y']:
        try:
            return datetime.strptime(date_str, fmt)
        except:
            continue
    
    return None


def filter_jobs(
    jobs: List[Dict],
    max_age_days: Optional[int] = None,
    top_k: int = 10,
) -> List[Dict]:
    """Filter jobs by date and return the most recent matches."""
    out = []
    
    for job in jobs:
        # Check job age
        if max_age_days is not None:
            job_date = parse_job_date(job.get("date_posted") or job.get("posted_at"))
            if job_date:
                age = (datetime.now() - job_date).days
                if age > max_age_days:
                    continue
        
        out.append(dict(job))

    # Sort by date (most recent first)
    def get_job_date(job):
        date = parse_job_date(job.get("date_posted") or job.get("posted_at"))
        return date if date else datetime.min
    
    out.sort(key=get_job_date, reverse=True)
    return out[:top_k]
