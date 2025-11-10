import boto3

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')

# Create the login table
table = dynamodb.create_table(
    TableName='login',
    KeySchema=[
        {
            'AttributeName': 'email',
            'KeyType': 'HASH'  # Partition key
        }
    ],
    AttributeDefinitions=[
        {
            'AttributeName': 'email',
            'AttributeType': 'S'
        }
    ],
    ProvisionedThroughput={
        'ReadCapacityUnits': 5,
        'WriteCapacityUnits': 5
    }
)


# Print out some table info
print(f"Table '{table.table_name}' created.")
print(f"Item count: {table.item_count}")
