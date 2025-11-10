# create_music_table.py

import boto3

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')  # Use your region

# Create the music table with title as partition key and artist as sort key
table = dynamodb.create_table(
    TableName='music',
    KeySchema=[
        {
            'AttributeName': 'title',
            'KeyType': 'HASH'  # Partition key
        },
        {
            'AttributeName': 'artist',
            'KeyType': 'RANGE'  # Sort key
        }
    ],
    AttributeDefinitions=[
        {
            'AttributeName': 'title',
            'AttributeType': 'S'
        },
        {
            'AttributeName': 'artist',
            'AttributeType': 'S'
        }
    ],
    ProvisionedThroughput={
        'ReadCapacityUnits': 5,
        'WriteCapacityUnits': 5
    }
)

# Wait for the table to become active
table.meta.client.get_waiter('table_exists').wait(TableName='music')

print(f"✅ Table '{table.table_name}' created successfully!")
