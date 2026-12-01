"""Seed the dedicated MySQL list benchmark after registering its test account."""

import hashlib
import sys
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.engine import make_url

from app.config import get_settings
from app.database import SessionLocal
from app.models import Document, DocumentFile, DocumentTag, Tag, User


def seed(email: str) -> None:
    settings = get_settings()
    url = make_url(settings.database_url)
    if settings.app_env != "test" or (url.host, url.database, url.username) != (
        "db", "litera_bench", "litera_bench"
    ):
        raise SystemExit("Use the isolated benchmark Compose database")

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    with SessionLocal.begin() as db:
        owner = db.scalar(select(User.id).where(User.email == email))
        if owner is None:
            raise SystemExit("Register the benchmark account first")
        count = db.scalar(select(func.count()).select_from(Document).where(Document.owner_id == owner))
        if count:
            raise SystemExit("Use an empty benchmark account; keep the original fixture for the second run")

        tags = []
        for index in range(2):
            name = f"benchmark-{index}"
            tags.append(Tag(id=str(uuid4()), owner_id=owner, name=name, normalized_name=name,
                            color="#FFFF00", created_at=now, updated_at=now))
        db.add_all(tags)
        db.flush()

        document_ids = []
        for index in range(50):
            document_id = str(uuid4())
            document_ids.append(document_id)
            db.add(Document(id=document_id, owner_id=owner, title=f"Benchmark paper {index:02d}",
                            authors=["Synthetic Author"], keywords=["bench"], year=2026,
                            version=1, parse_status="not_requested", created_at=now, updated_at=now))
        db.flush()
        for index, document_id in enumerate(document_ids):
            db.add(DocumentFile(id=str(uuid4()), document_id=document_id, owner_id=owner,
                                original_name=f"paper-{index:02d}.pdf", storage_key=f"{document_id}.pdf",
                                sha256=hashlib.sha256(str(index).encode()).hexdigest(),
                                size_bytes=1024, mime_type="application/pdf"))
            for tag in tags:
                db.add(DocumentTag(document_id=document_id, tag_id=tag.id, owner_id=owner))
    print("Seeded 50 synthetic document rows with two tags each")


if __name__ == "__main__":
    seed(sys.argv[1])
