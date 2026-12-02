import boto3
import json

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    ORDER_QUEUE,
    DLQ_NAME
)

# Connect to local SQS
sqs = boto3.client(
    "sqs",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

if __name__ == "__main__":

    # Create the dead-letter queue
    dlq_url = sqs.create_queue(
        QueueName=DLQ_NAME
    )["QueueUrl"]

    dlq_arn = sqs.get_queue_attributes(
        QueueUrl=dlq_url,
        AttributeNames=["QueueArn"]
    )["Attributes"]["QueueArn"]

    # Retrieve the main order queue
    main_url = sqs.get_queue_url(
        QueueName=ORDER_QUEUE
    )["QueueUrl"]

    # Configure the maximum number of message receives
    redrive_policy = {
        "deadLetterTargetArn": dlq_arn,
        "maxReceiveCount": "3"
    }

    sqs.set_queue_attributes(
        QueueUrl=main_url,
        Attributes={
            "RedrivePolicy": json.dumps(redrive_policy)
        }
    )

    print("Dead-letter queue created successfully.")
    print("DLQ URL:", dlq_url)
    print("Maximum receive count: 3")