import boto3
import json

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')
table = dynamodb.Table('music')


print("\n🔍 Scanning table to verify inserts:")
response = table.scan()
for item in response['Items']:
    print(item)

