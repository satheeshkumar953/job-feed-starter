
from fastapi import FastAPI, Query
from jobfeed.feed import load, search

app = FastAPI(title="Fresher Job Feed API")


@app.get("/jobs")
def get_jobs(
    city: str | None = None,
    q: str | None = Query(default=None, description="Search job title"),
):
    jobs = load()
    results = search(
        jobs,
        city=city,
        role_contains=q,
        fresher_only=True,
    )

    return {
        "count": len(results),
        "jobs": results,
    }
