import json
import uuid
import os
import boto3
from decimal import Decimal

# Connect to DynamoDB using Lambda environment settings
ENDPOINT = os.environ.get("AWS_ENDPOINT_URL", "http://localhost:4566")

db = boto3.resource("dynamodb", endpoint_url=ENDPOINT, region_name="us-east-1")

PRODUCTS = db.Table("Products")
CUSTOMERS = db.Table("Customers")


# Convert DynamoDB Decimal values into JSON-compatible numbers
def decimal_encoder(value):
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)

    raise TypeError("Unsupported data type")


# Build a standard HTTP response
def reply(code, payload):
    return {
        "statusCode": code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload, default=decimal_encoder),
    }


# Main Lambda handler
def lambda_handler(event, context):

    # Extract HTTP method, request path and JSON body
    method = event.get("httpMethod", "")
    path = event.get("path", "/").strip("/")
    body = json.loads(event.get("body") or "{}")

    # Separate resource name and item ID from the path
    parts = path.split("/") if path else []
    resource = parts[0] if parts else ""
    item_id = parts[1] if len(parts) > 1 else None

    # Product management endpoints
    if resource == "products":

        # Create a new product
        if method == "POST":
            item = {
                "product_id": str(uuid.uuid4()),
                "name": body["name"],
                "price": Decimal(str(body["price"])),
                "stock": int(body["stock"]),
                "category": body.get("category", "General"),
            }

            PRODUCTS.put_item(Item=item)

            return reply(201, item)

        # Retrieve a specific product
        if method == "GET" and item_id:
            result = PRODUCTS.get_item(Key={"product_id": item_id}).get("Item")

            if result:
                return reply(200, result)

            return reply(404, {"error": "Product not found"})

        # Retrieve all products
        if method == "GET":
            result = PRODUCTS.scan().get("Items", [])

            return reply(200, result)

    # Customer management endpoints
    if resource == "customers":

        # Register a new customer
        if method == "POST":
            item = {
                "customer_id": str(uuid.uuid4()),
                "name": body["name"],
                "email": body["email"],
                "city": body.get("city", ""),
            }

            CUSTOMERS.put_item(Item=item)

            return reply(201, item)

        # Retrieve a specific customer
        if method == "GET" and item_id:
            result = CUSTOMERS.get_item(Key={"customer_id": item_id}).get("Item")

            if result:
                return reply(200, result)

            return reply(404, {"error": "Customer not found"})

    # Handle unsupported endpoints
    return reply(404, {"error": "Unsupported endpoint"})
