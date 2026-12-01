import os

# Local Floci connection settings
AWS_ENDPOINT = os.getenv("AWS_ENDPOINT_URL", "http://localhost:4566")
AWS_REGION = "us-east-1"
AWS_ACCESS_KEY = "test"
AWS_SECRET_KEY = "test"

# DynamoDB table names
PRODUCTS_TABLE = "Products"
CUSTOMERS_TABLE = "Customers"
ORDERS_TABLE = "Orders"

# Lambda function names
API_FUNCTION = "ECommerceAPI"
WORKER_FUNCTION = "OrderProcessor"

# Lambda runtime and execution settings
LAMBDA_RUNTIME = "python3.12"
LAMBDA_ROLE = "arn:aws:iam::000000000000:role/ECommerceLambdaRole"
LAMBDA_ENDPOINT = "http://floci:4566"

# API Gateway settings
API_NAME = "ECommerceAPI"
API_STAGE = "dev"

# SQS queue names
ORDER_QUEUE = "ecommerce-order-queue"
NOTIFICATION_QUEUE = "ecommerce-notification-queue"
ANALYTICS_QUEUE = "ecommerce-analytics-queue"
DLQ_NAME = "ecommerce-order-dlq"

# SNS topic
SNS_TOPIC = "ecommerce-order-notifications"
