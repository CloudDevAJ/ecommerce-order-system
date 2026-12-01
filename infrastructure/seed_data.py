import boto3

from config import (
    AWS_ENDPOINT,
    AWS_REGION,
    AWS_ACCESS_KEY,
    AWS_SECRET_KEY,
    PRODUCTS_TABLE,
    CUSTOMERS_TABLE,
)

# Connect to local DynamoDB
db = boto3.resource(
    "dynamodb",
    endpoint_url=AWS_ENDPOINT,
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
)

products = db.Table(PRODUCTS_TABLE)
customers = db.Table(CUSTOMERS_TABLE)

# Sample product catalogue
product_data = [
    {
        "product_id": "P1001",
        "name": "Laptop",
        "price": 1200,
        "stock": 10,
        "category": "Electronics",
    },
    {
        "product_id": "P1002",
        "name": "Mouse",
        "price": 25,
        "stock": 50,
        "category": "Accessories",
    },
    {
        "product_id": "P1003",
        "name": "Keyboard",
        "price": 75,
        "stock": 30,
        "category": "Accessories",
    },
]

# Sample customer records
customer_data = [
    {
        "customer_id": "C1001",
        "name": "John Smith",
        "email": "john@example.com",
        "city": "Toronto",
    },
    {
        "customer_id": "C1002",
        "name": "Sarah Lee",
        "email": "sarah@example.com",
        "city": "Brantford",
    },
]

# Insert sample records into DynamoDB
if __name__ == "__main__":

    for item in product_data:
        products.put_item(Item=item)
        print(f"Product inserted: {item['name']}")

    for item in customer_data:
        customers.put_item(Item=item)
        print(f"Customer inserted: {item['name']}")

    print("\nSeed data inserted successfully.")
