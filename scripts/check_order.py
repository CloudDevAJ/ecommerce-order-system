import boto3
import json

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    NOTIFICATION_QUEUE
)

# Connect to local SQS
sqs = boto3.client(
    "sqs",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)


def check_order():

    # Retrieve the notification queue URL
    queue_url = sqs.get_queue_url(
        QueueName=NOTIFICATION_QUEUE
    )["QueueUrl"]

    # Receive an order notification
    response = sqs.receive_message(
        QueueUrl=queue_url,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=5
    )

    messages = response.get("Messages", [])

    if not messages:
        print("No order notifications available.")
        return

    for message in messages:

        # Extract the notification from the SNS envelope
        event = json.loads(message["Body"])

        if "Message" in event:
            event = json.loads(event["Message"])

        # Display order confirmation details
        print("\n===== ORDER NOTIFICATION =====")
        print("Event:", event["event"])
        print("Order ID:", event["order_id"])
        print("Customer ID:", event["customer_id"])
        print("Total Amount:", event["total_amount"])
        print("Message:", event["message"])
        print("==============================")

        # Delete the notification after inspection
        choice = input("\nDelete notification? (y/n): ")

        if choice.strip().lower() == "y":
            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=message["ReceiptHandle"]
            )

            print("Notification deleted successfully.")
        else:
            print("Notification retained in queue.")


if __name__ == "__main__":
    check_order()