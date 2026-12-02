import boto3
from zipfile import ZipFile

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    API_FUNCTION,
    WORKER_FUNCTION,
    LAMBDA_RUNTIME,
    LAMBDA_ROLE,
    LAMBDA_ENDPOINT,
    ORDER_QUEUE,
    SNS_TOPIC,
)

# Shared local AWS connection settings
settings = {
    "endpoint_url": AWS_ENDPOINT,
    "region_name": AWS_REGION,
    "aws_access_key_id": AWS_ACCESS_KEY,
    "aws_secret_access_key": AWS_SECRET_KEY,
}

client = boto3.client("lambda", **settings)
sqs = boto3.client("sqs", **settings)
sns = boto3.client("sns", **settings)


# Package a Lambda handler into a deployment ZIP
def package_lambda(source_path, zip_path):

    with ZipFile(zip_path, "w") as package:
        package.write(source_path, arcname="app.py")

    with open(zip_path, "rb") as file:
        return file.read()


# Create or update a Lambda function
def deploy_lambda(name, source_path, zip_path, variables):

    code = package_lambda(source_path, zip_path)

    environment = {"Variables": variables}

    try:
        client.get_function(FunctionName=name)

    except client.exceptions.ResourceNotFoundException:

        client.create_function(
            FunctionName=name,
            Runtime=LAMBDA_RUNTIME,
            Role=LAMBDA_ROLE,
            Handler="app.lambda_handler",
            Code={"ZipFile": code},
            Timeout=30,
            MemorySize=256,
            Environment=environment,
        )

        print(f"Lambda created: {name}")

    else:
        client.update_function_code(FunctionName=name, ZipFile=code)

        client.update_function_configuration(FunctionName=name, Environment=environment)

        print(f"Lambda updated: {name}")


if __name__ == "__main__":

    # Retrieve the order queue URL dynamically
    queue_url = sqs.get_queue_url(QueueName=ORDER_QUEUE)["QueueUrl"]

    # Ensure the queue URL is accessible inside Docker
    queue_url = queue_url.replace("http://localhost:4566", LAMBDA_ENDPOINT)

    # Retrieve the SNS topic ARN dynamically
    topic_arn = sns.create_topic(
        Name=SNS_TOPIC
    )["TopicArn"]

    # Deploy the API Lambda
    deploy_lambda(
        API_FUNCTION,
        "lambdas/ecommerce_api/app.py",
        "ecommerce_api.zip",
        {"AWS_ENDPOINT_URL": LAMBDA_ENDPOINT, "ORDER_QUEUE_URL": queue_url},
    )

    # Deploy the order processor with SNS configuration
    deploy_lambda(
        WORKER_FUNCTION,
        "lambdas/order_processor/app.py",
        "order_processor.zip",
        {
            "AWS_ENDPOINT_URL": LAMBDA_ENDPOINT,
            "SNS_TOPIC_ARN": topic_arn
        }
    )
