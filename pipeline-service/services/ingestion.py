import os
import requests
from datetime import date, datetime
from decimal import Decimal
from typing import List, Dict, Any

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from database import SessionLocal
from models.customer import Customer

FLASK_API_URL = os.environ.get("FLASK_API_URL", "http://mock-server:5000/api")


def get_flask_data(page: int, limit: int) -> Dict[str, Any]:
    session = requests.Session()
    retry = Retry(connect=3, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)

    url = f"{FLASK_API_URL}/customers?page={page}&limit={limit}"
    response = session.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def fetch_all_customers() -> List[Dict[str, Any]]:
    """Fetch all pages from the Flask mock server."""
    page = 1
    limit = 100
    all_records = []

    while True:
        data = get_flask_data(page, limit)
        records = data.get("data", [])
        if not records:
            break
        all_records.extend(records)
        total = data.get("total", 0)
        if len(all_records) >= total:
            break
        page += 1

    return all_records


def _parse_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """Parse string fields to proper Python types."""
    dob = record.get("date_of_birth")
    if dob and isinstance(dob, str):
        record["date_of_birth"] = date.fromisoformat(dob)

    cat = record.get("created_at")
    if cat and isinstance(cat, str):
        record["created_at"] = datetime.fromisoformat(cat)

    bal = record.get("account_balance")
    if bal is not None:
        record["account_balance"] = Decimal(str(bal))

    return record


def upsert_customers(records: List[Dict[str, Any]], db: Session) -> int:
    """
    Upsert into the customers table using PostgreSQL ON CONFLICT DO UPDATE.
    Updates all fields when customer_id already exists (no duplicates).
    """
    if not records:
        return 0

    parsed = [_parse_record(r) for r in records]

    stmt = pg_insert(Customer.__table__).values(parsed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        },
    )
    db.execute(stmt)
    db.commit()
    return len(records)


def run_ingestion() -> int:
    """Fetch all customers from Flask and upsert into PostgreSQL."""
    records = fetch_all_customers()
    db = SessionLocal()
    try:
        return upsert_customers(records, db)
    finally:
        db.close()
