# Event-Driven E-Commerce Order Management System

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-FF9900?logo=amazonwebservices&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Postman](https://img.shields.io/badge/Postman-FF6C37?logo=postman&logoColor=white)
![Boto3](https://img.shields.io/badge/Boto3-AWS_SDK-orange)

## Overview

An event-driven e-commerce backend that implements product management, customer registration, asynchronous order processing, and automated order confirmation notifications using AWS services emulated locally through Floci.

The project demonstrates how serverless cloud services can work together to build a loosely coupled application. Order creation and processing are separated using message queues, allowing the API to respond without waiting for background processing to finish.

The entire environment runs locally using Docker, allowing cloud infrastructure and application functionality to be developed and tested without requiring a paid AWS environment.

## Architecture

![System Architecture](docs/architecture.png)

The system uses API Gateway as the entry point for REST API requests. A Lambda function handles product, customer, and order management, while a separate Lambda function processes orders asynchronously.

### Order Processing Workflow

1. A customer submits an order through API Gateway.
2. The ECommerceAPI Lambda validates the customer, products, quantities, and available stock.
3. The order total is calculated and the order is stored in DynamoDB with a `PENDING` status.
4. An order message is sent to an SQS queue.
5. The OrderProcessor Lambda processes the message and updates the order status to `CONFIRMED`.
6. A confirmation event is published to an SNS topic.
7. SNS distributes the event to notification and analytics queues.
8. Failed order messages are handled through an SQS redrive policy and Dead Letter Queue.

## Features

- REST API for product, customer, and order management.
- Customer registration and product catalogue management.
- Automated order total calculation.
- Customer, product, quantity, and stock validation.
- Asynchronous order processing using SQS and Lambda.
- Event-driven notifications using SNS fan-out.
- Independent notification and analytics queues.
- Dead Letter Queue configuration for failed message processing.
- Python-based infrastructure provisioning and deployment.
- Reusable utility for inspecting and deleting order notifications.
- Local persistent storage using Docker volumes.
- End-to-end API testing using Postman.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and automation scripts |
| Boto3 | Programmatic interaction with AWS services |
| Amazon API Gateway | REST API entry point |
| AWS Lambda | API handling and background order processing |
| Amazon DynamoDB | Product, customer, and order storage |
| Amazon SQS | Asynchronous messaging and failure handling |
| Amazon SNS | Event distribution and notification fan-out |
| Docker Compose | Local environment configuration |
| Floci | Local AWS service emulation |
| Postman | API and integration testing |
| Git and GitHub | Version control |

## Cloud Resources

| Service | Resource |
|---|---|
| API Gateway | ECommerceAPI |
| Lambda | ECommerceAPI |
| Lambda | OrderProcessor |
| DynamoDB | Products |
| DynamoDB | Customers |
| DynamoDB | Orders |
| SQS | ecommerce-order-queue |
| SQS | ecommerce-notification-queue |
| SQS | ecommerce-analytics-queue |
| SQS | ecommerce-order-dlq |
| SNS | ecommerce-order-notifications |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | Retrieve all products |
| GET | `/products/{product_id}` | Retrieve a specific product |
| POST | `/products` | Create a product |
| POST | `/customers` | Register a customer |
| GET | `/customers/{customer_id}` | Retrieve customer details |
| POST | `/orders` | Create an order |
| GET | `/orders/{order_id}` | Retrieve order details and status |

## Project Structure

```text
ecommerce-order-system/
├── config.py
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── README.md
│
├── infrastructure/
│   ├── setup_resources.py
│   ├── seed_data.py
│   ├── create_queue.py
│   ├── create_sns.py
│   ├── create_notification_queues.py
│   ├── subscribe_queues.py
│   └── create_dlq.py
│
├── lambdas/
│   ├── ecommerce_api/
│   │   └── app.py
│   └── order_processor/
│       └── app.py
│
├── scripts/
│   ├── deploy_lambdas.py
│   ├── deploy_api.py
│   ├── connect_queue.py
│   └── check_order.py
│
├── docs/
│   ├── architecture.drawio
│   └── architecture.png
│
└── screenshots/
    ├── lab1/
    ├── lab2/
    ├── lab3/
    ├── lab4/
    └── lab5/
```

## Getting Started

### Prerequisites

- Python 3
- Docker Desktop
- Docker Compose
- AWS CLI
- Git
- Postman or Postman VS Code extension

### 1. Clone the Repository

```bash
git clone https://github.com/CloudDevAJ/ecommerce-order-system.git
cd ecommerce-order-system
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the Local AWS Environment

```bash
docker compose up -d
```

Verify the container is running:

```bash
docker compose ps
```

The local AWS endpoint is available at:

```text
http://localhost:4566
```

### 4. Configure AWS CLI

For Windows PowerShell:

```powershell
$env:AWS_ACCESS_KEY_ID="test"
$env:AWS_SECRET_ACCESS_KEY="test"
$env:AWS_DEFAULT_REGION="us-east-1"
$env:AWS_ENDPOINT_URL="http://localhost:4566"
$env:AWS_PAGER=""
```

These credentials are placeholders used for local AWS emulation and are not production AWS credentials.

### 5. Provision Infrastructure

Run the following commands from the project root:

```bash
python -m infrastructure.setup_resources
python -m infrastructure.seed_data
python -m infrastructure.create_queue
python -m infrastructure.create_sns
python -m infrastructure.create_notification_queues
python -m infrastructure.subscribe_queues
python -m infrastructure.create_dlq
```

### 6. Deploy Lambda Functions and API Gateway

```bash
python -m scripts.deploy_lambdas
python -m scripts.deploy_api
python -m scripts.connect_queue
```

The deployment scripts package Lambda functions, configure environment variables, create API Gateway integrations, and connect the order queue to the background processing function.

### 7. Retrieve the API URL

```powershell
$api_id = aws apigateway get-rest-apis --query "items[?name=='ECommerceAPI'].id | [0]" --output text

$base_url = "http://localhost:4566/restapis/$api_id/dev/_user_request_"

$base_url
```

Use the returned URL as the base URL for API requests in Postman.

## End-to-End Demonstration

### 1. List Products

```http
GET /products
```

Retrieve the available products from DynamoDB.

### 2. Register a Customer

```http
POST /customers
```

```json
{
    "name": "Demo Customer",
    "email": "demo@example.com",
    "city": "Toronto"
}
```

Save the customer ID returned by the API.

### 3. Create an Order

```http
POST /orders
```

```json
{
    "customer_id": "<customer_id>",
    "items": [
        {
            "product_id": "P1001",
            "quantity": 1
        },
        {
            "product_id": "P1002",
            "quantity": 2
        }
    ]
}
```

Using the initial seed data, the expected order total is $1,250. The order is initially created with a `PENDING` status.

### 4. Retrieve the Order

```http
GET /orders/{order_id}
```

After asynchronous processing, the order status changes to `CONFIRMED`.

### 5. Inspect the Confirmation Notification

```bash
python -m scripts.check_order
```

Example output:

```text
===== ORDER NOTIFICATION =====
Event: ORDER_CONFIRMED
Order ID: <order_id>
Customer ID: <customer_id>
Total Amount: 1250
Message: Your order has been confirmed.
==============================

Delete notification? (y/n):
```

The utility allows the notification to be inspected before deletion from the SQS queue.

Deleting a notification does not delete the original order from DynamoDB.

## Fault Tolerance and Error Handling

The application validates incoming order requests before creating an order.

| Scenario | Expected Result |
|---|---|
| Valid order | Order created and processed |
| Unknown customer | HTTP 404 |
| Unknown product | HTTP 404 |
| Insufficient stock | HTTP 400 |
| Invalid quantity | HTTP 400 |
| Order processing failure | Message retry and configured DLQ redrive |

The main order queue is configured with a redrive policy and a maximum receive count of three. Messages that repeatedly fail processing are intended to be redirected to the Dead Letter Queue for investigation.

## Implementation and Testing

The project was implemented incrementally across five development stages.

| Stage | Implementation | Evidence |
|---|---|---|
| 1 | Product and customer management | [Screenshots](screenshots/lab1/) |
| 2 | Order management and validation | [Screenshots](screenshots/lab2/) |
| 3 | Asynchronous order processing | [Screenshots](screenshots/lab3/) |
| 4 | SNS notifications and fan-out | [Screenshots](screenshots/lab4/) |
| 5 | Integration testing and fault tolerance | [Screenshots](screenshots/lab5/) |

### API Testing

![Product Catalogue](screenshots/lab5/postman-list-products.png)

### Order Creation

![Order Creation](screenshots/lab5/postman-create-order.png)

### Asynchronous Order Confirmation

![Confirmed Order](screenshots/lab5/postman-confirmed-order.png)

### Notification Delivery

![Order Notification](screenshots/lab5/order-notification.png)

## Challenges and Lessons Learned

During development, I gained practical experience integrating multiple cloud services rather than using each service independently.

Some of the key concepts I learned include:

- Separating API request handling from background processing using message queues.
- Configuring Lambda event source mappings for asynchronous execution.
- Using SNS fan-out to distribute an event to multiple subscribers.
- Packaging and deploying Python Lambda functions programmatically.
- Managing local infrastructure through reusable Boto3 scripts.
- Understanding SQS visibility timeouts, receipt handles, message retries, and Dead Letter Queues.
- Troubleshooting service connectivity between the host machine and Docker containers.
- Testing a complete application workflow through Postman.

## Current Limitations and Future Improvements

This project is a local proof of concept designed to demonstrate cloud architecture and service integration.

Potential future improvements include:

- Deploying the infrastructure to AWS using Terraform or CloudFormation.
- Adding authentication and authorization.
- Implementing transactional inventory updates and stock reservation.
- Improving duplicate-message handling and reliable event publishing.
- Adding automated unit and integration tests.
- Implementing structured logging and CloudWatch monitoring.
- Adding CI/CD with GitHub Actions.
- Building a frontend for customer and order management.

## Stop the Environment

```bash
docker compose down
```

The Docker bind mount allows local service data to persist between environment restarts.

## Project Background

Developed as part of my Computer Science studies specializing in Cloud Computing at Sheridan College.

The project combines five practical cloud development labs into a complete event-driven application, with additional deployment automation, centralized configuration, and notification inspection utilities.