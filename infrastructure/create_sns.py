import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    SNS_TOPIC
)

# Connect to local SNS
sns = boto3.client(
    "sns",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)

# Create the order confirmation topic
if __name__ == "__main__":
    response = sns.create_topic(Name=SNS_TOPIC)

    print("SNS topic created:")
    print(response["TopicArn"])