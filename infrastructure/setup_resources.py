import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    PRODUCTS_TABLE,
    CUSTOMERS_TABLE,
    ORDERS_TABLE,
)

# Connect to local DynamoDB
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
)


# Create a table if it does not already exist
def create_table(name, key):

    existing_tables = [t.name for t in dynamodb.tables.all()]

    if name in existing_tables:
        print(f"{name} already exists.")
        return

    table = dynamodb.create_table(
        TableName=name,
        KeySchema=[{"AttributeName": key, "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": key, "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )

    # Wait until the table is available
    table.wait_until_exists()

    print(f"Created table: {name}")


# Provision the required database tables
if __name__ == "__main__":
    create_table(PRODUCTS_TABLE, "product_id")
    create_table(CUSTOMERS_TABLE, "customer_id")
    create_table(ORDERS_TABLE, "order_id")
