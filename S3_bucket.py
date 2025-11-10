import boto3
import json
import requests
import os

# Configuration
BUCKET_NAME = 'group-67-images-bucket'

# Create a local directory to store images
os.makedirs("artist_images", exist_ok=True)

# Connect to S3
s3 = boto3.client('s3', region_name='us-west-2')

# Load the JSON file
with open('2025a1.json', 'r') as f:
    data = json.load(f)

songs = data['songs']

# Download and upload images
for song in songs:
    image_url = song['img_url']
    filename = image_url.split("/")[-1]
    local_path = os.path.join("artist_images", filename)

    # Download image
    image_data = requests.get(image_url).content
    with open(local_path, 'wb') as f:
        f.write(image_data)

    # Upload to S3
    s3.upload_file(local_path, BUCKET_NAME, filename)


    print(f"Done: {filename}")
