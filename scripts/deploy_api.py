import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    API_NAME,
    API_STAGE,
    API_FUNCTION,
)

# Shared connection settings
settings = {
    "endpoint_url": AWS_ENDPOINT,
    "region_name": AWS_REGION,
    "aws_access_key_id": AWS_ACCESS_KEY,
    "aws_secret_access_key": AWS_SECRET_KEY,
}

api = boto3.client("apigateway", **settings)
lam = boto3.client("lambda", **settings)


def deploy_api():

    # Reuse the REST API if it already exists
    existing_apis = api.get_rest_apis()["items"]

    rest_api = next((item for item in existing_apis if item["name"] == API_NAME), None)

    if rest_api is None:
        rest_api = api.create_rest_api(
            name=API_NAME, description="E-Commerce Order Management REST API"
        )

    api_id = rest_api["id"]

    # Locate the root API resource
    resources = api.get_resources(restApiId=api_id)["items"]

    root_id = next(item["id"] for item in resources if item["path"] == "/")

    # Create or reuse the catch-all proxy resource
    proxy = next((item for item in resources if item["path"] == "/{proxy+}"), None)

    if proxy is None:
        proxy = api.create_resource(
            restApiId=api_id, parentId=root_id, pathPart="{proxy+}"
        )

    # Retrieve the deployed Lambda ARN
    function_arn = lam.get_function(FunctionName=API_FUNCTION)["Configuration"][
        "FunctionArn"
    ]

    integration_uri = (
        f"arn:aws:apigateway:{AWS_REGION}:lambda:"
        f"path/2015-03-31/functions/{function_arn}/invocations"
    )

    # Connect both resources to the Lambda function
    for resource_id in [root_id, proxy["id"]]:

        try:
            api.put_method(
                restApiId=api_id,
                resourceId=resource_id,
                httpMethod="ANY",
                authorizationType="NONE",
            )

        except api.exceptions.ConflictException:
            pass

        api.put_integration(
            restApiId=api_id,
            resourceId=resource_id,
            httpMethod="ANY",
            type="AWS_PROXY",
            integrationHttpMethod="POST",
            uri=integration_uri,
        )

    # Allow API Gateway to invoke the Lambda function
    account_id = function_arn.split(":")[4]

    try:
        lam.add_permission(
            FunctionName=API_FUNCTION,
            StatementId=f"apigateway-{api_id}",
            Action="lambda:InvokeFunction",
            Principal="apigateway.amazonaws.com",
            SourceArn=(
                f"arn:aws:execute-api:{AWS_REGION}:" f"{account_id}:{api_id}/*/*/*"
            ),
        )

    except lam.exceptions.ResourceConflictException:
        pass

    # Deploy the API to the development stage
    api.create_deployment(restApiId=api_id, stageName=API_STAGE)

    base_url = f"{AWS_ENDPOINT}/restapis/" f"{api_id}/{API_STAGE}/_user_request_"

    print("API deployed successfully.")
    print("API ID:", api_id)
    print("Base URL:", base_url)


if __name__ == "__main__":
    deploy_api()
