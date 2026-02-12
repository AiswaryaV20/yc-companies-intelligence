import hashlib
import time
from datetime import datetime

from sqlalchemy.orm import sessionmaker

from db.database import engine
from db.models import Company, CompanySnapshot, ScrapeRun

from scraper.yc_index import fetch_company_index
from scraper.yc_detail import fetch_company_details

SessionLocal = sessionmaker(bind=engine)


def compute_hash(data: dict) -> str:
    raw = "|".join([
        str(data.get("batch")),
        str(data.get("stage")),
        str(data.get("description")),
        str(data.get("location")),
        ",".join(sorted(data.get("tags") or [])),
        str(data.get("employee_range")),
    ])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ingest():
    session = SessionLocal()
    run_start = datetime.utcnow()

    stats = {
        "new": 0,
        "updated": 0,
        "unchanged": 0,
        "failed": 0,
        "total_time_ms": 0,
        "slowest_ms": 0,
    }

    companies = fetch_company_index()
    total = len(companies)

    scrape_run = ScrapeRun(
        started_at=run_start,
        total_companies=total,
    )
    session.add(scrape_run)
    session.commit()

    print(f"🔍 Processing {total} companies")

    for idx, c in enumerate(companies, start=1):
        start = time.time()

        try:
            details = fetch_company_details(c["profile_url"])

            snapshot_data = {
                "batch": details.get("batch"),
                "stage": details.get("stage"),
                "description": details.get("description"),
                "location": details.get("location"),
                "tags": details.get("tags") or [],
                "employee_range": details.get("employee_range"),
            }

            data_hash = compute_hash(snapshot_data)

            company = (
                session.query(Company)
                .filter_by(yc_company_id=c["yc_company_id"])
                .first()
            )

            if company is None:
                company = Company(
                    yc_company_id=c["yc_company_id"],
                    name=details.get("name"),
                    domain=None,
                    first_seen_at=datetime.utcnow(),
                    last_seen_at=datetime.utcnow(),
                    is_active=True,
                )
                session.add(company)
                session.commit()

                snapshot = CompanySnapshot(
                    company_id=company.id,
                    data_hash=data_hash,
                    **snapshot_data,
                )
                session.add(snapshot)
                session.commit()

                stats["new"] += 1

            else:
                company.last_seen_at = datetime.utcnow()

                last_snapshot = (
                    session.query(CompanySnapshot)
                    .filter_by(company_id=company.id)
                    .order_by(CompanySnapshot.scraped_at.desc())
                    .first()
                )

                if last_snapshot and last_snapshot.data_hash == data_hash:
                    stats["unchanged"] += 1
                else:
                    snapshot = CompanySnapshot(
                        company_id=company.id,
                        data_hash=data_hash,
                        **snapshot_data,
                    )
                    session.add(snapshot)
                    stats["updated"] += 1

                session.commit()

            elapsed = int((time.time() - start) * 1000)
            stats["total_time_ms"] += elapsed
            stats["slowest_ms"] = max(stats["slowest_ms"], elapsed)

            print(f"[{idx}] {c['yc_company_id']} — {elapsed} ms")

        except Exception as e:
            session.rollback()
            stats["failed"] += 1
            print(f"[ERROR] {c['yc_company_id']}: {e}")

    scrape_run.ended_at = datetime.utcnow()
    scrape_run.new_companies = stats["new"]
    scrape_run.updated_companies = stats["updated"]
    scrape_run.unchanged_companies = stats["unchanged"]
    scrape_run.failed_companies = stats["failed"]

    if total > 0:
        scrape_run.avg_time_per_company_ms = stats["total_time_ms"] // total

    session.commit()
    session.close()

    print("\n📊 INGEST SUMMARY")
    for k in ["new", "updated", "unchanged", "failed"]:
        print(f"{k}: {stats[k]}")


if __name__ == "__main__":
    ingest()
