import boto3

from config import AWS_ENDPOINT, AWS_REGION, AWS_ACCESS_KEY, AWS_SECRET_KEY, ORDER_QUEUE

# Connect to the local SQS service
sqs = boto3.client(
    "sqs",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
)

# Create the order processing queue
if __name__ == "__main__":
    response = sqs.create_queue(
        QueueName=ORDER_QUEUE, Attributes={"VisibilityTimeout": "60"}
    )

    print("Order queue created successfully.")
    print("Queue URL:", response["QueueUrl"])
