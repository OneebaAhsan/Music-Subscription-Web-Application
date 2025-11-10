import boto3
import json

# Connect to DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-west-2')
table = dynamodb.Table('music')

# Load JSON file
with open('2025a1.json', 'r') as f:
    data = json.load(f)

# Access the song list from the 'songs' key
songs = data.get('songs', [])

# Check and insert
if isinstance(songs, list):
    for song in songs:
        try:
            # Optionally rename 'img_url' to 'image_url' to match table schema
            if 'img_url' in song:
                song['image_url'] = song.pop('img_url')

            # Convert year to int (DynamoDB supports Number, not string for Number fields)
            if 'year' in song:
                song['year'] = int(song['year'])

            table.put_item(Item=song)
            print(f"Inserted: {song['title']} by {song['artist']}")
        except Exception as e:
            print(f"Error inserting song: {e}")
else:
    print("'songs' key does not contain a list.")
