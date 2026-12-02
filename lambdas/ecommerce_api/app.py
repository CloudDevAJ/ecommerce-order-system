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
ORDERS = db.Table("Orders")

# Connect to SQS for asynchronous order processing
sqs = boto3.client("sqs", endpoint_url=ENDPOINT, region_name="us-east-1")

QUEUE_URL = os.environ["ORDER_QUEUE_URL"]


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

            # Validate product price and stock
            if item["price"] < 0 or item["stock"] < 0:
                return reply(400, {"error": "Price and stock must be non-negative"})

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

    # Order management endpoints
    if resource == "orders":

        # Create a new order
        if method == "POST":
            customer_id = body.get("customer_id")
            requested_items = body.get("items", [])

            # Validate required order information
            if not customer_id or not requested_items:
                return reply(400, {"error": "customer_id and items are required"})

            # Verify that the customer exists
            customer = CUSTOMERS.get_item(Key={"customer_id": customer_id}).get("Item")

            if not customer:
                return reply(404, {"error": "Customer not found"})

            total = Decimal("0")
            items = []

            # Validate each product and calculate the order total
            for requested in requested_items:

                product_id = requested.get("product_id")
                quantity = requested.get("quantity")

                if not product_id or type(quantity) is not int or quantity <= 0:
                    return reply(
                        400,
                        {
                            "error": "Each item requires product_id "
                            "and positive integer quantity"
                        },
                    )

                # Retrieve the product from DynamoDB
                product = PRODUCTS.get_item(Key={"product_id": product_id}).get("Item")

                if not product:
                    return reply(404, {"error": f"Product not found: {product_id}"})

                # Check available inventory
                if int(product["stock"]) < quantity:
                    return reply(400, {"error": f"Insufficient stock for {product_id}"})

                price = Decimal(str(product["price"]))
                total += price * quantity

                items.append(
                    {
                        "product_id": product_id,
                        "name": product["name"],
                        "quantity": quantity,
                        "price": price,
                    }
                )

            # Build the order record
            order = {
                "order_id": str(uuid.uuid4()),
                "customer_id": customer_id,
                "items": items,
                "total_amount": total,
                "status": "PENDING",
            }

            # Store the order in DynamoDB
            ORDERS.put_item(Item=order)

            # Send the order to SQS for background processing
            sqs.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps(
                    {"order_id": order["order_id"], "customer_id": customer_id}
                ),
            )

            return reply(201, {"message": "Order created", "order": order})

        # Retrieve an existing order by its ID
        if method == "GET" and item_id:
            order = ORDERS.get_item(Key={"order_id": item_id}).get("Item")

            if order:
                return reply(200, order)

            return reply(404, {"error": "Order not found"})

    # Handle unsupported endpoints
    return reply(404, {"error": "Unsupported endpoint"})
