import boto3
from zipfile import ZipFile

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    API_FUNCTION,
    LAMBDA_RUNTIME,
    LAMBDA_ROLE,
    LAMBDA_ENDPOINT,
)

# Connect to the local Lambda service
client = boto3.client(
    "lambda",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
)


# Package the Python handler into a ZIP file
def package_lambda():
    zip_path = "ecommerce_api.zip"

    with ZipFile(zip_path, "w") as package:
        package.write("lambdas/ecommerce_api/app.py", arcname="app.py")

    print("Lambda deployment package created.")

    with open(zip_path, "rb") as file:
        return file.read()


# Create or update the Lambda function
def deploy_lambda():
    code = package_lambda()

    environment = {"Variables": {"AWS_ENDPOINT_URL": LAMBDA_ENDPOINT}}

    try:
        client.get_function(FunctionName=API_FUNCTION)

    except client.exceptions.ResourceNotFoundException:

        # Deploy the function for the first time
        client.create_function(
            FunctionName=API_FUNCTION,
            Runtime=LAMBDA_RUNTIME,
            Role=LAMBDA_ROLE,
            Handler="app.lambda_handler",
            Code={"ZipFile": code},
            Timeout=30,
            MemorySize=256,
            Environment=environment,
        )

        print(f"Lambda created: {API_FUNCTION}")

    else:

        # Update the existing function during future deployments
        client.update_function_code(FunctionName=API_FUNCTION, ZipFile=code)

        client.update_function_configuration(
            FunctionName=API_FUNCTION, Environment=environment
        )

        print(f"Lambda updated: {API_FUNCTION}")


if __name__ == "__main__":
    deploy_lambda()
