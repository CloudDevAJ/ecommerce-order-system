import json
import os
import boto3
from decimal import Decimal

# Connect to local AWS services
ENDPOINT = os.environ.get(
    "AWS_ENDPOINT_URL",
    "http://localhost:4566"
)

db = boto3.resource(
    "dynamodb",
    endpoint_url=ENDPOINT,
    region_name="us-east-1"
)

sns = boto3.client(
    "sns",
    endpoint_url=ENDPOINT,
    region_name="us-east-1"
)

ORDERS = db.Table("Orders")
TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


# Convert DynamoDB numbers to JSON-compatible values
def decimal_encoder(value):
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)

    raise TypeError("Unsupported data type")


def lambda_handler(event, context):

    # Process each SQS message
    for record in event.get("Records", []):

        message = json.loads(record["body"])
        order_id = message["order_id"]

        # Retrieve the order
        order = ORDERS.get_item(
            Key={"order_id": order_id}
        ).get("Item")

        if not order:
            raise ValueError(f"Missing order: {order_id}")

        # Skip already confirmed orders
        if order.get("status") == "CONFIRMED":
            print(f"Order already confirmed: {order_id}")
            continue

        # Confirm the order in DynamoDB
        ORDERS.update_item(
            Key={"order_id": order_id},
            UpdateExpression="SET #s = :s",
            ExpressionAttributeNames={
                "#s": "status"
            },
            ExpressionAttributeValues={
                ":s": "CONFIRMED"
            }
        )

        # Build the confirmation event
        notification = {
            "event": "ORDER_CONFIRMED",
            "order_id": order_id,
            "customer_id": order["customer_id"],
            "total_amount": order["total_amount"],
            "message": "Your order has been confirmed."
        }

        # Publish the event to all SNS subscribers
        sns.publish(
            TopicArn=TOPIC_ARN,
            Subject="Order confirmation",
            Message=json.dumps(
                notification,
                default=decimal_encoder
            )
        )

        print(f"Confirmed order: {order_id}")
        print("Order notification published.")

    return {
        "statusCode": 200,
        "body": "Processed"
    }