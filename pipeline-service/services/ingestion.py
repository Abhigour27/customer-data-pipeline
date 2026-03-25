import requests
import dlt
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from models.customer import Customer
from datetime import datetime
import os

FLASK_URL = "http://mock-server:5000"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/customer_db")


def fetch_all_customers():
    """fetch all customers from flask server handling pagination"""
    all_customers = []
    page = 1
    limit = 10

    while True:
        resp = requests.get(f"{FLASK_URL}/api/customers", params={"page": page, "limit": limit})
        resp.raise_for_status()
        data = resp.json()

        all_customers.extend(data["data"])

        # check if we got all
        if page * limit >= data["total"]:
            break
        page += 1

    return all_customers


@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
def customers_resource():
    """dlt resource that yields customer data from flask"""
    customers = fetch_all_customers()
    for customer in customers:
        yield customer


def run_dlt_pipeline():
    """run the dlt pipeline to load data into postgres"""
    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination="postgres",
        dataset_name="public",
        credentials=DATABASE_URL
    )

    load_info = pipeline.run(customers_resource())
    return load_info


def upsert_customers(db: Session, customers_data: list):
    """upsert customers into postgres using sqlalchemy - insert if new, update if exists"""
    count = 0
    for c in customers_data:
        dob = None
        if c.get("date_of_birth"):
            dob = datetime.strptime(c["date_of_birth"], "%Y-%m-%d").date()

        created = None
        if c.get("created_at"):
            created = datetime.fromisoformat(c["created_at"])

        stmt = insert(Customer).values(
            customer_id=c["customer_id"],
            first_name=c["first_name"],
            last_name=c["last_name"],
            email=c["email"],
            phone=c.get("phone"),
            address=c.get("address"),
            date_of_birth=dob,
            account_balance=c.get("account_balance"),
            created_at=created
        )

        # on conflict update everything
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
            }
        )

        db.execute(stmt)
        count += 1

    db.commit()
    return count
