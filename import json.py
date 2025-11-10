import json

# Open and read the file
with open('2025a1.json', 'r') as file:
    data = json.load(file)

# Print the whole JSON content
print(json.dumps(data, indent=4))  # Makes it pretty!
