# main flask file for the application
from flask import Flask, render_template, request, redirect, url_for, session, flash
import boto3
import json
import os
import requests
from werkzeug.security import generate_password_hash, check_password_hash

# removing these cause we are now accessing from aws, no longer using direct db
# Import our custom modules
# from db.dynamo_login import LoginOperations
# from db.dynamo_music import MusicOperations
# from db.dynamo_sub import SubscriptionOperations
# from s3.s3_operations import S3Operations

import os
random_string = os.urandom(24).hex()  # generate a secure random key

# prod link
API_BASE_URL = 'https://2oyd2psocg.execute-api.us-west-2.amazonaws.com/prod'

############ debugging functions ###############

def check_table_structure():
    dynamodb = boto3.resource('dynamodb', region_name='us-west-2')
    client = dynamodb.meta.client
    
    try:
        response = client.describe_table(TableName='login')
        print("Table structure:")
        print(response)
        
        # check the key schema
        key_schema = response['Table']['KeySchema']
        print(f"Key schema: {key_schema}")
        
        # check if email is the partition key
        partition_key = next((attr for attr in key_schema if attr['KeyType'] == 'HASH'), None)
        if partition_key and partition_key['AttributeName'] == 'email':
            print("Table structure is correct: email is the partition key")
        else:
            print("Warning: Table structure doesn't match expected. The partition key should be 'email'")
            
    except Exception as e:
        print(f"Error checking table structure: {e}")


def check_aws_credentials():
    try:
        # check if credentials exist and can be used
        session = boto3.Session()
        credentials = session.get_credentials()
        
        if credentials is None:
            print("Error: No AWS credentials found")
            return
            
        # print the access key (first few chars for verification)
        access_key = credentials.access_key
        if access_key:
            print(f"Using AWS Access Key: {access_key[:5]}...{access_key[-3:]}")
        
        # test if we can list tables (basic permission test)
        client = boto3.client('dynamodb', region_name='us-west-2')
        tables = client.list_tables()
        print(f"Available tables: {tables['TableNames']}")
        
    except Exception as e:
        print(f"Error checking AWS credentials: {e}")


def list_all_tables():
    client = boto3.client('dynamodb', region_name='us-west-2')
    tables = client.list_tables()
    print(f"All tables in us-west-2: {tables['TableNames']}")
    
    # check for tables containing 'login' in their name
    login_tables = [t for t in tables['TableNames'] if 'login' in t.lower()]
    if login_tables:
        print(f"Possible login tables: {login_tables}")
    else:
        print("No tables found containing 'login' in their name")

def check_s3_bucket():
    try:
        # use the same bucket name as in your application
        bucket_name = 'group-67-images-bucket'
        region = 'us-west-2'
        
        s3 = boto3.client('s3', region_name=region)
        
        # check if bucket exists
        response = s3.list_buckets()
        buckets = [bucket['Name'] for bucket in response['Buckets']]
        
        if bucket_name in buckets:
            print(f"S3 bucket {bucket_name} exists")
            
            # list some objects in the bucket
            objects = s3.list_objects_v2(Bucket=bucket_name, MaxKeys=5)
            
            if 'Contents' in objects:
                print(f"Sample objects in bucket:")
                for obj in objects['Contents']:
                    print(f" - {obj['Key']} ({obj['Size']} bytes)")
            else:
                print(f"Bucket appears to be empty")
        else:
            print(f"S3 bucket {bucket_name} does not exist. Available buckets: {buckets}")
            
    except Exception as e:
        print(f"Error checking S3 bucket: {e}")


#### calling denugging funcs
print("=== CHECKING AWS CREDENTIALS ===")
check_aws_credentials()

print("\n=== LISTING ALL TABLES ===")
list_all_tables()

print("\n=== CHECKING TABLE STRUCTURE ===")
check_table_structure()

print("\n=== CHECKING S3 BUCKET ===")
check_s3_bucket()

########### Debugging ends ##########################

# initialize Flask app
app = Flask(__name__)
app.secret_key = random_string  # to be replaced with ssh key from AWS

# AWS configuration
region = 'us-west-2'
dynamodb = boto3.resource('dynamodb', region_name=region)
s3 = boto3.client('s3', region_name=region)
# bucket_name = 's3_bucket_name'  # to be repalced by bucket name. have to ask ROhan

# comment cause no longer in use 
# initialize opertions with AWS resources
# login_ops = LoginOperations(region=region)
# music_ops = MusicOperations(region=region)
# subscription_ops = SubscriptionOperations(region=region)
# s3_ops = S3Operations('group-67-images-bucket')  # to be replaced with bucket name  


# Database tables
# login_table = dynamodb.Table('login_dev')
# music_table = dynamodb.Table('music')

# redirect to login page
@app.route('/')
def index():
    return redirect(url_for('login'))

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         email = request.form.get('email')
#         password = request.form.get('password')
        
#         success, username = login_ops.validate_login(email, password)
        
#         if success:
#             session['email'] = email
#             session['username'] = username
#             return redirect(url_for('main'))
#         else:
#             flash('Email or password is invalid')
    
#     return render_template('login.html')

# handle user login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/login",
                json={'email': email, 'password': password}
            )
            
            if response.status_code == 200:
                data = response.json()
                session['email'] = data['email']
                session['username'] = data['user_name']
                return redirect(url_for('main'))
            else:
                flash('Email or password is invalid')
        except Exception as e:
            flash(f'Error connecting to service: {str(e)}')
    
    return render_template('login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         email = request.form.get('email')
#         username = request.form.get('username')
#         password = request.form.get('password')
        
#         # check if email already exists
#         if login_ops.check_email_exists(email):
#             flash('The email already exists')
#         else:
#             # register new user
#             if login_ops.register_user(email, username, password):
#                 flash('Registration successful! Please login.')
#                 return redirect(url_for('login'))
#             else:
#                 flash('Error registering user. Please try again.')
#     return render_template('register.html')

# handle user registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/users/register",
                json={'email': email, 'username': username, 'password': password}
            )
            
            if response.status_code == 201:
                flash('Registration successful! Please login.')
                return redirect(url_for('login'))
            elif response.status_code == 409:
                flash('The email already exists')
            else:
                flash(f'Error registering user: {response.json().get("message", "Please try again")}')
        except Exception as e:
            flash(f'Error connecting to service: {str(e)}')
    
    return render_template('register.html')


# @app.route('/main')
# def main():
#     if 'email' not in session:
#         return redirect(url_for('login'))
    
#     username = session.get('username')
#     email = session.get('email')
    
#     # get search parameters
#     title = request.args.get('title')
#     artist = request.args.get('artist')
#     year = request.args.get('year')
#     album = request.args.get('album')
    
#     search_performed = any([title, artist, year, album])
#     search_results = []
    
#     if search_performed:
#         # query songs based on parameters
#         songs = music_ops.query_songs(title, artist, year, album)
        
#         # generate S3 URLs for images
#         for song in songs:
#             # Debug the image_url field
#             print(f"Original image_url: {song.get('image_url', '')}")
            
#             # extract filename - handle both full URLs and just filenames
#             if 'image_url' in song:
#                 image_url = song['image_url']
#                 # extract filename from URL or use the value directly if it's already a filename
#                 if '/' in image_url:
#                     image_filename = image_url.split('/')[-1]
#                 else:
#                     image_filename = image_url
                
#                 print(f"Extracted image filename: {image_filename}")
                
#                 # generate a presigned URL for the image
#                 presigned_url = s3_ops.generate_presigned_url(image_filename)
#                 print(f"Generated presigned URL: {presigned_url}")
                
#                 song['image_url'] = presigned_url
#                 song['image_filename'] = image_filename
        
#         search_results = songs
    
#     # get user subscriptions
#     subscriptions = subscription_ops.get_user_subscriptions(email)
    
#     # generate S3 URLs for subscription images
#     for sub in subscriptions:
#         image_filename = sub.get('image_filename')
#         sub['image_url'] = s3_ops.generate_presigned_url(image_filename)
    
#     return render_template(
#         'main.html',
#         username=username,
#         search_results=search_results,
#         search_performed=search_performed,
#         subscriptions=subscriptions
#     )

@app.route('/main')
def main():
    if 'email' not in session:
        return redirect(url_for('login'))
    
    username = session.get('username')
    email = session.get('email')
    
    # get search parameters
    title = request.args.get('title')
    artist = request.args.get('artist')
    year = request.args.get('year')
    album = request.args.get('album')
    
    search_performed = any([title, artist, year, album])
    search_results = []
    
    if search_performed:
        # build query parameters
        query_params = {}
        if title:
            query_params['title'] = title
        if artist:
            query_params['artist'] = artist
        if year:
            query_params['year'] = year
        if album:
            query_params['album'] = album
        
        # call the music API endpoint
        try:
            response = requests.get(f"{API_BASE_URL}/music", params=query_params)
            
            if response.status_code == 200:
                songs = response.json()
                
                # get image URLs for each song
                for song in songs:
                    if 'image_url' in song:
                        image_filename = song['image_url'].split('/')[-1] if '/' in song['image_url'] else song['image_url']
                        img_response = requests.get(f"{API_BASE_URL}/images", params={'filename': image_filename})
                        
                        if img_response.status_code == 200:
                            song['image_url'] = img_response.json()['url']
                            song['image_filename'] = image_filename
                
                search_results = songs
            else:
                flash(f'Error retrieving music: {response.json().get("message", "")}')
        except Exception as e:
            flash(f'Error connecting to service: {str(e)}')
    
    # get user subscriptions
    try:
        response = requests.get(
            f"{API_BASE_URL}/subscription/list",
            params={'email': email}
        )
        
        if response.status_code == 200:
            subscriptions = response.json()
            
            # get image URLs for each subscription
            for sub in subscriptions:
                image_filename = sub.get('image_filename')
                if image_filename:
                    img_response = requests.get(
                        f"{API_BASE_URL}/images",
                        params={'filename': image_filename}
                    )
                    
                    if img_response.status_code == 200:
                        sub['image_url'] = img_response.json()['url']
        else:
            subscriptions = []
            flash(f'Error retrieving subscriptions: {response.json().get("message", "")}')
    except Exception as e:
        subscriptions = []
        flash(f'Error connecting to service: {str(e)}')
    
    return render_template(
        'main.html',
        username=username,
        search_results=search_results,
        search_performed=search_performed,
        subscriptions=subscriptions
    )


# @app.route('/subscribe', methods=['POST'])
# def subscribe():
#     if 'email' not in session:
#         return redirect(url_for('login'))
    
#     email = session.get('email')
#     title = request.form.get('title')
#     artist = request.form.get('artist')
#     year = request.form.get('year')
#     album = request.form.get('album')
#     image_filename = request.form.get('image_filename')
    
#     # add subscription
#     if subscription_ops.add_subscription(email, title, artist, year, album, image_filename):
#         flash('Song subscribed successfully!')
#     else:
#         flash('Error subscribing to song. Please try again.')
    
#     return redirect(url_for('main'))

# subscribe to a song
@app.route('/subscribe', methods=['POST'])
def subscribe():
    if 'email' not in session:
        return redirect(url_for('login'))
    
    email = session.get('email')
    title = request.form.get('title')
    artist = request.form.get('artist')
    year = request.form.get('year')
    album = request.form.get('album')
    image_filename = request.form.get('image_filename')
    
    # call the subscribe API endpoint
    try:
        response = requests.post(
            f"{API_BASE_URL}/subscription/add",
            json={
                'email': email,
                'title': title,
                'artist': artist,
                'year': year,
                'album': album,
                'image_filename': image_filename
            }
        )
        
        if response.status_code == 201:
            flash('Song subscribed successfully!')
        else:
            flash(f'Error subscribing to song: {response.json().get("message", "Please try again")}')
    except Exception as e:
        flash(f'Error connecting to service: {str(e)}')
    
    return redirect(url_for('main'))

# @app.route('/unsubscribe', methods=['POST'])
# def unsubscribe():
#     if 'email' not in session:
#         return redirect(url_for('login'))
    
#     email = session.get('email')
#     song_id = request.form.get('song_id')
    
#     # remove subscription
#     if subscription_ops.remove_subscription(email, song_id):
#         flash('Song removed from subscriptions.')
#     else:
#         flash('Error removing song. Please try again.')
    
#     return redirect(url_for('main'))

# unsubscribe from a song
@app.route('/unsubscribe', methods=['POST'])
def unsubscribe():
    if 'email' not in session:
        return redirect(url_for('login'))
    
    email = session.get('email')
    song_id = request.form.get('song_id')
    
    try:
        response = requests.delete(
            f"{API_BASE_URL}/subscription/remove",
            params={'email': email, 'song_id': song_id}
        )
        
        if response.status_code == 200:
            flash('Song removed from subscriptions.')
        else:
            flash(f'Error removing song: {response.json().get("message", "Please try again")}')
    except Exception as e:
        flash(f'Error connecting to service: {str(e)}')
    
    return redirect(url_for('main'))

# logout user
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=80)  # locally it is 5000