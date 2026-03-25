import json
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

DATA_FILE = "data/customers.json"

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"}), 200

@app.route("/api/customers", methods=["GET"])
def get_customers():
    customers = load_data()
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return jsonify({"error": "Invalid pagination parameters"}), 400

    if page < 1 or limit < 1:
        return jsonify({"error": "Page and limit must be positive integers"}), 400

    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    paginated_data = customers[start_idx:end_idx]

    return jsonify({
        "data": paginated_data,
        "total": len(customers),
        "page": page,
        "limit": limit
    }), 200

@app.route("/api/customers/<string:customer_id>", methods=["GET"])
def get_customer(customer_id):
    customers = load_data()
    customer = next((c for c in customers if str(c.get("customer_id")) == customer_id), None)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer), 200

if __name__ == "__main__":
    if not os.path.exists(DATA_FILE):
        print(f"Warning: {DATA_FILE} not found. Attempting to generate...")
        try:
            import generate_data
            generate_data.generate_customers(25)
        except Exception as e:
            print(f"Failed to generate data: {e}")
            
    app.run(host="0.0.0.0", port=5000)
