import boto3

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')

# Reference the table
table = dynamodb.Table('login_dev')

# Config
student_id = 's4052274'
first_name = 'Rohan'
last_name = 'CR'

# Insert users
for i in range(10):
    email = f"{student_id}{i}@student.rmit.edu.au"
    user_name = f"{first_name}{last_name}{i}"
    password = str(123000 + i)

    try:
        table.put_item(
            Item={
                'email': email,
                'user_name': user_name,
                'password': password
            }
        )
        print(f"✅ Inserted: {email}")
    except Exception as e:
        print(f"❌ Failed to insert {email}: {e}")

# === SCAN AND PRINT ALL ITEMS ===
print("\n🔎 Verifying data from table:")
response = table.scan()
items = response.get('Items', [])

if items:
    for item in items:
        print(item)
else:
    print("❌ Table is still empty.")
