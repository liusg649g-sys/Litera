"""Exercise the PR #4 transaction boundary in a fresh isolated MySQL project."""
import json
import logging
import sys
import time
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import event, func, select, text

sys.path.insert(0, "/tmp")
import litera_upload_probe_base as base
from app import extraction, extraction_worker, rag
from app.metadata_extraction import FieldCandidate, LayerResult
from app.models import Document, ExtractionJob, ExtractionResult, User

logging.getLogger().setLevel(logging.CRITICAL)


def sign_in(client):
    account = {"email": f"{uuid4().hex}@example.com", "password": uuid4().hex}
    assert client.post("/api/v1/auth/register", json={**account, "displayName": "Acceptance fixture"}).status_code == 201
    response = client.post("/api/v1/auth/login", json=account)
    assert response.status_code == 200
    client.headers["x-csrf-token"] = response.json()["csrfToken"]
    with base.SessionLocal() as db:
        return db.scalar(select(User.id).where(User.email == account["email"]))


def verify_permissions(owner, other, anonymous, doc_id):
    url = f"/api/v1/documents/{doc_id}"
    before = owner.get(url).json()
    unknown = "/api/v1/documents/00000000-0000-0000-0000-000000000000"
    assert anonymous.get(url).status_code == 401
    assert anonymous.get(url + "/extraction-candidates").status_code == 401
    assert anonymous.get(url + "/content").status_code == 401
    for suffix in ("", "/extraction-candidates", "/content"):
        foreign, missing = other.get(url + suffix), other.get(unknown + suffix)
        assert (foreign.status_code, missing.status_code) == (404, 404)
        def semantics(response):
            return {k: v for k, v in response.json()["error"].items() if k != "requestId"}
        assert semantics(foreign) == semantics(missing)
    assert other.patch(url, json={"title": "Blocked test write", "version": before["version"]}).status_code == 404
    after = owner.get(url).json()
    assert (after["title"], after["version"]) == (before["title"], before["version"])
    print("PASS authorization anonymous=401 cross_account_and_missing=404 details_candidates_and_pdf=true title_and_version_unchanged=true")


def verify_rollback(client, stage):
    pdf = base.pdf_data(stage)
    persist = extraction.persist_extraction
    staged = {}

    def inject(db, job, doc, *args):
        if stage == "after_job_flush":
            staged.update(base.snapshot(db, doc.id))
            raise RuntimeError("probe: post-job flush")
        result = persist(db, job, doc, *args)

        def fail_before_commit(session):
            session.flush()
            staged.update(base.snapshot(session, doc.id))
            assert doc.parse_status == "processing" and doc.extraction_version == job.version_id
            with base.SessionLocal() as separate_session:
                assert list(base.snapshot(separate_session, doc.id).values()) == [1, 1, 0, 0, 0, 0]
            raise RuntimeError("probe: before caller commit")

        event.listen(db, "before_commit", fail_before_commit, once=True)
        return result

    with patch.object(extraction, "persist_extraction", inject):
        response = base.upload(client, pdf)
    assert response.status_code == 201
    doc_id = response.json()["id"]
    expected = [1, 1, 1, 0, 0, 0] if stage == "after_job_flush" else [1, 1, 1, 1, 1, 1]
    assert list(staged.values()) == expected, staged
    with base.SessionLocal() as db:
        persisted = base.snapshot(db, doc_id)
        assert list(persisted.values()) == [1, 1, 0, 0, 0, 0], persisted
    detail = client.get(f"/api/v1/documents/{doc_id}").json()
    assert detail["parseStatus"] == "not_requested" and not detail["extractionVersion"]
    base.check_source(client, doc_id, pdf)
    print(f"PASS rollback_{stage}", json.dumps({"staged": staged, "persisted": persisted, "parse_status": detail["parseStatus"], "has_version": bool(detail["extractionVersion"]), "original_pdf_unchanged": True}))
    return doc_id, pdf


def wait_for_claim(doc_id):
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        job = extraction_worker._claim_job()
        if job is not None:
            assert job.document_id == doc_id and job.status == "processing"
            return job
        time.sleep(0.2)
    raise AssertionError("Expected job was not claimable within 8 seconds")


def process_job(doc_id, recover_first=False):
    job = wait_for_claim(doc_id)
    if recover_first:
        extraction_worker._recover_interrupted_jobs()
        with base.SessionLocal() as db:
            assert db.get(ExtractionJob, job.id).status == "queued"
        reclaimed = wait_for_claim(doc_id)
        assert reclaimed.id == job.id and reclaimed.version_id == job.version_id
        job = reclaimed

    async def fixture_layer3(page_texts):
        assert any("Synthetic Litera acceptance fixture" in page for page in page_texts)
        return LayerResult(layer="llm", fields={"title": FieldCandidate("Worker synthetic result", "llm", 0.99)})

    with patch.object(extraction_worker, "extract_llm", fixture_layer3), patch.object(rag, "trigger_index_build"):
        extraction_worker._safe_run(job)
    with base.SessionLocal() as db:
        doc = db.get(Document, doc_id)
        persisted = db.get(ExtractionJob, job.id)
        result = db.scalar(select(ExtractionResult).where(ExtractionResult.document_id == doc_id))
        counts = base.snapshot(db, doc_id)
        assert list(counts.values()) == [1, 1, 1, 1, 1, 1], counts
        assert doc.extraction_version == persisted.version_id == result.extraction_version
        assert doc.parse_status == persisted.status == "completed"
        assert persisted.attempts == 0
    print(("PASS worker_recovery" if recover_first else "PASS normal_worker_consumption") + " job=completed document=completed attempts=0 same_version=true one_row_per_table=true layer3=fixture")


def main():
    with base.SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(User)) == 0
        print("Source:", sys.argv[1], "MySQL:", db.scalar(text("SELECT VERSION()")), "Migration:", db.scalar(text("SELECT version_num FROM alembic_version")))
    with (
        TestClient(base.app, headers={"Origin": base.origin}) as owner,
        TestClient(base.app, headers={"Origin": base.origin}) as other,
        TestClient(base.app) as anonymous,
    ):
        owner_id = sign_in(owner)
        sign_in(other)
        base.verify_concurrency(owner, owner_id)
        with base.SessionLocal() as db:
            normal = db.scalar(select(Document).where(Document.owner_id == owner_id))
            doc_id = normal.id
            assert normal.parse_status == "processing" and normal.extraction_version
        verify_permissions(owner, other, anonymous, doc_id)
        process_job(doc_id)
        verify_rollback(owner, "after_job_flush")
        retried_doc, pdf = verify_rollback(owner, "before_caller_commit")
        retry = owner.post(f"/api/v1/documents/{retried_doc}/extract")
        assert retry.status_code == 200 and retry.json()["jobStatus"] == "queued"
        assert owner.get(f"/api/v1/documents/{retried_doc}").json()["parseStatus"] == "processing"
        base.check_source(owner, retried_doc, pdf)
        print("PASS manual_retry recovered_from_rollback=true job=queued document=processing original_pdf_unchanged=true")
        process_job(retried_doc, recover_first=True)
        assert extraction_worker._claim_job() is None
    print("RESULT PASS: 7/7")


if __name__ == "__main__":
    main()
