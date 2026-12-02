import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    ORDER_QUEUE,
    WORKER_FUNCTION,
)

# Shared AWS connection settings
settings = {
    "endpoint_url": AWS_ENDPOINT,
    "region_name": AWS_REGION,
    "aws_access_key_id": AWS_ACCESS_KEY,
    "aws_secret_access_key": AWS_SECRET_KEY,
}

lam = boto3.client("lambda", **settings)
sqs = boto3.client("sqs", **settings)


if __name__ == "__main__":

    # Retrieve the order queue URL and ARN
    queue_url = sqs.get_queue_url(QueueName=ORDER_QUEUE)["QueueUrl"]

    queue_arn = sqs.get_queue_attributes(
        QueueUrl=queue_url, AttributeNames=["QueueArn"]
    )["Attributes"]["QueueArn"]

    # Check for an existing event source mapping
    mappings = lam.list_event_source_mappings(
        FunctionName=WORKER_FUNCTION, EventSourceArn=queue_arn
    )["EventSourceMappings"]

    if mappings:
        print("Event source mapping already exists.")

    else:
        response = lam.create_event_source_mapping(
            EventSourceArn=queue_arn,
            FunctionName=WORKER_FUNCTION,
            BatchSize=1,
            Enabled=True,
        )

        print("Event source mapping created.")
        print("Mapping UUID:", response["UUID"])
