import json
import uuid
import random
from datetime import datetime, timedelta
import os

def generate_customers(n=25):
    first_names = ["John", "Jane", "Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Heidi"]
    last_names = ["Smith", "Doe", "Johnson", "Brown", "Williams", "Jones", "Garcia", "Miller", "Davis", "Rodriguez"]
    
    customers = []
    for _ in range(n):
        first = random.choice(first_names)
        last = random.choice(last_names)
        customer_id = str(uuid.uuid4())
        customers.append({
            "customer_id": customer_id,
            "first_name": first,
            "last_name": last,
            "email": f"{first.lower()}.{last.lower()}@example.com",
            "phone": f"+1-555-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
            "address": f"{random.randint(100, 9999)} Main St, City, Country",
            "date_of_birth": (datetime.now() - timedelta(days=random.randint(7000, 20000))).strftime("%Y-%m-%d"),
            "account_balance": round(random.uniform(100.0, 10000.0), 2),
            "created_at": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%dT%H:%M:%S")
        })
    
    os.makedirs("data", exist_ok=True)
    with open("data/customers.json", "w") as f:
        json.dump(customers, f, indent=2)

if __name__ == "__main__":
    generate_customers(25)
    print("Generated 25 customers in data/customers.json")
