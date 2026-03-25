import os
import requests
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import engine, get_db, Base
from models.customer import Customer
from services.ingestion import run_ingestion

# Create tables if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Pipeline Service")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/ingest")
def ingest_data():
    flask_url = os.environ.get("FLASK_API_URL", "http://mock-server:5000/api")
    try:
        # Verify mock server is reachable before starting
        resp = requests.get(f"{flask_url}/health", timeout=5)
        if resp.status_code != 200:
            raise HTTPException(status_code=503, detail="Mock server is not healthy")
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Cannot connect to mock server")

    try:
        records_processed = run_ingestion()
        return {"status": "success", "records_processed": records_processed}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be positive integers")
    offset = (page - 1) * limit
    total = db.query(func.count(Customer.customer_id)).scalar()
    customers = db.query(Customer).offset(offset).limit(limit).all()
    return {
        "data": customers,
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
