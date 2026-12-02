import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    NOTIFICATION_QUEUE,
    ANALYTICS_QUEUE
)

# Connect to local SQS
sqs = boto3.client(
    "sqs",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

# Create both subscriber queues
if __name__ == "__main__":
    for name in [NOTIFICATION_QUEUE, ANALYTICS_QUEUE]:

        response = sqs.create_queue(QueueName=name)

        print(f"Queue ready: {name}")
        print(response["QueueUrl"])