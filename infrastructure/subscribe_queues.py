import boto3
import json

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    SNS_TOPIC,
    NOTIFICATION_QUEUE,
    ANALYTICS_QUEUE
)

# Shared AWS connection settings
settings = {
    "endpoint_url": AWS_ENDPOINT,
    "region_name": AWS_REGION,
    "aws_access_key_id": AWS_ACCESS_KEY,
    "aws_secret_access_key": AWS_SECRET_KEY
}

sns = boto3.client("sns", **settings)
sqs = boto3.client("sqs", **settings)

if __name__ == "__main__":

    topic_arn = sns.create_topic(
        Name=SNS_TOPIC
    )["TopicArn"]

    for name in [NOTIFICATION_QUEUE, ANALYTICS_QUEUE]:

        queue_url = sqs.get_queue_url(
            QueueName=name
        )["QueueUrl"]

        queue_arn = sqs.get_queue_attributes(
            QueueUrl=queue_url,
            AttributeNames=["QueueArn"]
        )["Attributes"]["QueueArn"]

        # Allow the SNS topic to send messages to this queue
        policy = {
            "Version": "2012-10-17",
            "Statement": [{
                "Effect": "Allow",
                "Principal": {
                    "Service": "sns.amazonaws.com"
                },
                "Action": "sqs:SendMessage",
                "Resource": queue_arn,
                "Condition": {
                    "ArnEquals": {
                        "aws:SourceArn": topic_arn
                    }
                }
            }]
        }

        sqs.set_queue_attributes(
            QueueUrl=queue_url,
            Attributes={"Policy": json.dumps(policy)}
        )

        # Subscribe the queue to the topic
        sns.subscribe(
            TopicArn=topic_arn,
            Protocol="sqs",
            Endpoint=queue_arn
        )

        print(f"Subscribed: {name}")