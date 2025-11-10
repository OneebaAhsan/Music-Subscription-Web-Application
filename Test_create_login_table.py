import boto3

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')

# Create the login_dev table with a SORT key
table = dynamodb.create_table(
    TableName='login_dev',
    KeySchema=[
        {
            'AttributeName': 'email',
            'KeyType': 'HASH'  # Partition key
        },
        # {
        #     'AttributeName': 'user_name',
        #     'KeyType': 'RANGE'  # Sort key
        # }
    ],
    AttributeDefinitions=[
        {
            'AttributeName': 'email',
            'AttributeType': 'S'
        },
        # {
        #     'AttributeName': 'user_name',
        #     'AttributeType': 'S'
        # }
    ],
    ProvisionedThroughput={
        'ReadCapacityUnits': 5,
        'WriteCapacityUnits': 5
    }
)

# Wait for it to be ready (optional but safe)
table.meta.client.get_waiter('table_exists').wait(TableName='login_dev')

# Print confirmation
print(f"✅ Table '{table.table_name}' created with sort key.")
print(f"Item count: {table.item_count}")
