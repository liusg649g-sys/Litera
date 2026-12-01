import sys
from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from app.config import get_settings
from app.database import SessionLocal
from app.extraction_worker import _recover_interrupted_jobs
from app.models import ExtractionJob, ExtractionResult

settings = get_settings()
url = make_url(settings.database_url)
assert settings.app_env == "test"
assert (url.host, url.database, url.username) == ("db", "litera_bench", "litera_bench")
document_id = sys.argv[1]

def read_state(db):
    jobs = db.scalars(select(ExtractionJob).where(ExtractionJob.document_id == document_id)).all()
    assert len(jobs) == 1, f"Expected one job, found {len(jobs)}"
    job = jobs[0]
    count = db.scalar(
        select(func.count()).select_from(ExtractionResult).where(
            ExtractionResult.document_id == document_id,
            ExtractionResult.extraction_version == job.version_id,
        )
    )
    assert count == 1, f"Expected one result, found {count}"
    return job

with SessionLocal.begin() as db:
    job = read_state(db)
    assert job.status == "queued"
    identity = (job.id, job.version_id, job.attempts)
    job.status = "processing"
print("After duplicate upload: jobs=1, results for the original version=1")

_recover_interrupted_jobs()

with SessionLocal() as db:
    job = read_state(db)
    assert (job.id, job.version_id, job.attempts) == identity
    assert job.status == "queued" and job.next_retry_at is not None
print("Recovery helper: processing -> queued, job identity/version/attempts unchanged, results=1")
