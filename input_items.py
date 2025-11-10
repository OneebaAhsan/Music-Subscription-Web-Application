import boto3

# connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')

# reference to the existing table named login (not login_dev)
table = dynamodb.Table('login')

# here we have set attributes as student ID, first name and last name to be used to generate the 10 dummy users
student_id = 's4052274'
first_name = 'Rohan'    
last_name = 'CR'           

# code to generate 10 random users
for i in range(10):
    email = f"{student_id}{i}@student.rmit.edu.au"
    user_name = f"{first_name}{last_name}{i}"
    password = str(123000 + i)  # to create random passwords

    # insert into DynamoDB
    table.put_item(
        Item={
            'email': email,
            'user_name': user_name,
            'password': password
        }
    )

    print(f"Inserted: {email} | {user_name} | {password}")