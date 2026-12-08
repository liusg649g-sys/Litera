"""Run in a fresh, isolated Litera bench API container with the Worker stopped."""

import hashlib
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas
from sqlalchemy import func, select, text
from sqlalchemy.engine import make_url

from app import documents, extraction
from app.config import get_settings
from app.database import SessionLocal
from app.main import app
from app.models import Document, DocumentChunk, DocumentFile, DocumentPage, ExtractionJob, ExtractionResult, User


settings = get_settings()
url = make_url(settings.database_url)
root = settings.pdf_storage_root.resolve()
assert settings.app_env == "test"
assert (url.drivername, url.host, url.database, url.username) == (
    "mysql+pymysql", "db", "litera_bench", "litera_bench"
)
assert root == Path("/tmp/litera-bench-pdfs")
origin = settings.public_origin
tables = (Document, DocumentFile, ExtractionJob, ExtractionResult, DocumentPage, DocumentChunk)


def pdf_data(label):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.setTitle(label)
    pdf.drawString(70, 700, f"Synthetic Litera acceptance fixture. {label}. " * 3)
    pdf.save()
    return buffer.getvalue()


def count_rows(db, model, document_id):
    column = Document.id if model is Document else model.document_id
    return db.scalar(select(func.count()).select_from(model).where(column == document_id))


def snapshot(db, document_id):
    return {model.__tablename__: count_rows(db, model, document_id) for model in tables}


def upload(client, pdf):
    return client.post("/api/v1/documents", files={"file": ("synthetic.pdf", pdf, "application/pdf")})


def check_source(client, document_id, pdf):
    response = client.get(f"/api/v1/documents/{document_id}/content")
    assert response.status_code == 200
    assert response.content == pdf
    assert (root / f"{document_id}.pdf").read_bytes() == pdf


def verify_concurrency(client, owner_id):
    pdf = pdf_data("Concurrent upload")
    digest = hashlib.sha256(pdf).hexdigest()
    barrier = Barrier(2, timeout=15)
    original_lookup = documents.duplicate

    def synchronize_initial_reads(db, owner, file_hash):
        match = original_lookup(db, owner, file_hash)
        if (owner, file_hash) == (owner_id, digest) and match is None:
            barrier.wait()
        return match

    def submit(_):
        # Each request has an independent client and database transaction.
        with TestClient(app, headers=dict(client.headers), cookies=dict(client.cookies)) as caller:
            return upload(caller, pdf)

    with patch.object(documents, "duplicate", synchronize_initial_reads):
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = sorted(pool.map(submit, range(2)), key=lambda result: result.status_code)

    created, rejected = responses
    assert [created.status_code, rejected.status_code] == [201, 409]
    assert rejected.json()["error"]["code"] == "DUPLICATE_DOCUMENT"
    document_id = created.json()["id"]
    with SessionLocal() as db:
        counts = snapshot(db, document_id)
        assert all(counts[model.__tablename__] == 1 for model in tables[:4]), counts
        assert db.scalar(select(func.count()).select_from(Document).where(Document.owner_id == owner_id)) == 1
        assert db.scalar(select(func.count()).select_from(DocumentFile).where(DocumentFile.sha256 == digest)) == 1
        job = db.scalar(select(ExtractionJob).where(ExtractionJob.document_id == document_id))
        result = db.scalar(select(ExtractionResult).where(ExtractionResult.document_id == document_id))
        assert job.status == "queued" and job.version_id == result.extraction_version
    check_source(client, document_id, pdf)
    assert sorted(path.name for path in root.iterdir()) == [f"{document_id}.pdf"]
    print("PASS concurrent_upload", json.dumps({"statuses": [201, 409], "error": "DUPLICATE_DOCUMENT", "rows": counts, "pdfs": 1}))


def verify_rollback(client, stage):
    pdf = pdf_data(stage)
    original_persist = extraction.persist_extraction
    staged = {}

    def interrupt_before_commit(db, job, doc, layer1, layer2, page_texts):
        def interrupt():
            db.flush()
            staged.update(snapshot(db, doc.id))
            raise RuntimeError(f"acceptance probe: {stage}")

        if stage == "after_job_flush":
            interrupt()

        original_commit = db.commit
        commit_count = 0

        def intercept_commit():
            nonlocal commit_count
            commit_count += 1
            if stage == "before_first_extraction_commit" or commit_count == 2:
                interrupt()
            return original_commit()

        with patch.object(db, "commit", intercept_commit):
            return original_persist(db, job, doc, layer1, layer2, page_texts)

    with patch.object(extraction, "persist_extraction", interrupt_before_commit):
        response = upload(client, pdf)
    assert response.status_code == 201, response.status_code
    assert staged["extraction_jobs"] == 1, staged
    assert staged["extraction_results"] == int(stage != "after_job_flush"), staged
    if stage != "after_job_flush":
        assert staged["document_pages"] > 0 and staged["document_chunks"] > 0, staged
    else:
        assert staged["document_pages"] == staged["document_chunks"] == 0, staged
    document_id = response.json()["id"]
    detail = client.get(f"/api/v1/documents/{document_id}")
    assert detail.status_code == 200
    with SessionLocal() as db:
        persisted = snapshot(db, document_id)
        job = db.scalar(select(ExtractionJob).where(ExtractionJob.document_id == document_id))
        job_status = job.status if job else None
    check_source(client, document_id, pdf)
    status = detail.json()["parseStatus"]
    has_version = bool(detail.json()["extractionVersion"])
    passed = [persisted[model.__tablename__] for model in tables] == [1, 1, 0, 0, 0, 0]
    passed = passed and status == "not_requested" and not has_version
    print(f"{'PASS' if passed else 'FAIL'} rollback_{stage}", json.dumps({"upload": 201, "staged": staged, "persisted": persisted, "parse_status": status, "has_extraction_version": has_version, "worker_job_status": job_status, "pdf_unchanged": True}))
    return passed


def main():
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(User)) == 0, "Use a fresh bench database"
        print("Source:", sys.argv[1], "MySQL:", db.scalar(text("SELECT VERSION()")), "Migration:", db.scalar(text("SELECT version_num FROM alembic_version")))
    with TestClient(app, headers={"Origin": origin}) as client:
        credentials = {"email": f"{uuid4().hex}@example.com", "password": uuid4().hex}
        registered = client.post("/api/v1/auth/register", json={**credentials, "displayName": "Acceptance probe"})
        assert registered.status_code == 201, (registered.status_code, registered.json().get("error", {}).get("code"))
        signed_in = client.post("/api/v1/auth/login", json=credentials)
        assert signed_in.status_code == 200
        client.headers["x-csrf-token"] = signed_in.json()["csrfToken"]
        with SessionLocal() as db:
            owner_id = db.scalar(select(User.id).where(User.email == credentials["email"]))
        verify_concurrency(client, owner_id)
        rollback_results = [verify_rollback(client, stage) for stage in (
            "after_job_flush", "before_first_extraction_commit", "before_second_extraction_commit"
        )]
    count = 1 + sum(rollback_results)
    print(f"RESULT {'PASS' if count == 4 else 'FAIL'}: {count}/4")
    return 0 if count == 4 else 1


if __name__ == "__main__":
    sys.exit(main())
