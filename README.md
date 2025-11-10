# Music Subscription Web Application

A Flask-based music subscription web application with serverless AWS backend, enabling users to search, browse, and subscribe to music from a catalog of 75+ artists.

## Architecture

- **Frontend**: Flask web application with HTML/CSS templates
- **Backend**: AWS Lambda functions (serverless)
- **Database**: AWS DynamoDB (3 tables: login, music, subscriptions)
- **Storage**: AWS S3 (artist images)
- **API**: AWS API Gateway (REST API)

## Technologies Used

- Python 3.x
- Flask 2.3.3
- Boto3 (AWS SDK)
- AWS Lambda
- AWS DynamoDB
- AWS S3
- AWS API Gateway

---

## Prerequisites

1. **Python 3.x** installed on your system
2. **AWS Account** with appropriate permissions
3. **AWS CLI** configured with your credentials
4. **Git** (optional, for cloning)

---

## Setup Instructions

### 1. Configure AWS Credentials

Set up your AWS credentials using one of the following methods:

**Option A: AWS CLI Configuration**
```bash
aws configure
```
Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region: `us-west-2`
- Default output format: `json`

**Option B: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

**Option C: Credentials File**
Create `~/.aws/credentials` file:
```ini
[default]
aws_access_key_id = your_access_key
aws_secret_access_key = your_secret_key
```

---

### 2. Install Dependencies

Navigate to the project directory and install required packages:

```bash
cd music-subscription-app
pip install -r requirements.txt
```

Or install manually:
```bash
pip install flask==2.3.3 boto3==1.28.39 werkzeug==2.3.7 requests
```

---

### 3. Set Up AWS Infrastructure

#### A. Create DynamoDB Tables

**Create Login Table:**
```bash
python create_login_table.py
```

**Create Music Table:**
```bash
python music_table.py
```

**Note:** The subscriptions table is automatically created by the Lambda function on first use.

#### B. Create S3 Bucket

1. Go to AWS S3 Console
2. Create a bucket named: `group-67-images-bucket`
3. Region: `us-west-2`
4. Make sure the bucket is accessible by your Lambda functions

#### C. Upload Artist Images to S3

Ensure you have the `2025a1.json` file in the project directory, then run:

```bash
python S3_bucket.py
```

This will:
- Download all artist images from URLs in the JSON file
- Store them locally in `artist_images/` folder
- Upload them to your S3 bucket

#### D. Populate Music Database

```bash
python Insert_music_data.py
```

This inserts all song data from `2025a1.json` into the DynamoDB `music` table.

---

### 4. Deploy Lambda Functions

For each Lambda function in the `lambda_functions/` directory:

1. **user_management.py** - Handles login and registration
2. **music_catalog.py** - Handles music search queries
3. **subscription_management.py** - Manages user subscriptions
4. **s3_access.py** - Generates presigned URLs for images
5. **health_check.py** - API health check endpoint

#### Deploy Steps:

**Option A: Using AWS Console**
1. Go to AWS Lambda Console
2. Create a new function for each file
3. Runtime: Python 3.x
4. Upload the `.zip` file or paste the code
5. Set execution role with permissions for DynamoDB and S3
6. Set timeout to 30 seconds

**Option B: Using AWS CLI**
```bash
# Example for user_management function
cd lambda_functions
zip user_management.zip user_management.py
aws lambda create-function \
  --function-name user_management \
  --runtime python3.9 \
  --role arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-execution-role \
  --handler user_management.lambda_handler \
  --zip-file fileb://user_management.zip \
  --region us-west-2
```

Repeat for all Lambda functions.

---

### 5. Configure API Gateway

1. Go to AWS API Gateway Console
2. Create a new REST API
3. Create the following endpoints:

| Method | Path | Lambda Function |
|--------|------|----------------|
| POST | /users/login | user_management |
| POST | /users/register | user_management |
| GET | /music | music_catalog |
| GET | /images | s3_access |
| POST | /subscription/add | subscription_management |
| DELETE | /subscription/remove | subscription_management |
| GET | /subscription/list | subscription_management |
| GET | /health | health_check |

4. Enable CORS for all endpoints
5. Deploy the API to a stage (e.g., `prod`)
6. Note your API Gateway URL (e.g., `https://xxxxx.execute-api.us-west-2.amazonaws.com/prod`)

---

### 6. Run the Application

**For Development (local testing):**
```bash
python app.py
```

The application will run on `http://localhost:5000`

**For Production (AWS EC2 or server):**
```bash
python app.py
```

This will run on port 80 (requires root/admin privileges).

---

## Usage

1. **Register**: Create a new account with email, username, and password
2. **Login**: Sign in with your credentials
3. **Search**: Find music by title, artist, year, or album
4. **Subscribe**: Add songs to your personal subscription list
5. **Manage**: View and remove subscriptions from your dashboard

---

## Project Structure

```
music-subscription-app/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── 2025a1.json                 # Music data source
├── db/                         # Database operations (legacy)
│   ├── dynamo_login.py
│   ├── dynamo_music.py
│   └── dynamo_sub.py
├── lambda_functions/           # AWS Lambda functions
│   ├── user_management.py
│   ├── music_catalog.py
│   ├── subscription_management.py
│   ├── s3_access.py
│   └── health_check.py
├── templates/                  # HTML templates
│   ├── login.html
│   ├── register.html
│   └── main.html
├── static/                     # Static assets
│   └── css/
│       └── style.css
├── artist_images/              # Downloaded artist images
├── create_login_table.py       # Script to create login table
├── music_table.py              # Script to create music table
├── Insert_music_data.py        # Script to populate music data
└── S3_bucket.py                # Script to upload images to S3
```

---

## Troubleshooting

### AWS Credentials Error
```
Error: Unable to locate credentials
```
**Solution**: Ensure AWS credentials are properly configured (see Step 1)

### DynamoDB Table Not Found
```
Error: Requested resource not found
```
**Solution**: Run the table creation scripts:
```bash
python create_login_table.py
python music_table.py
```

### S3 Access Denied
```
Error: Access Denied
```
**Solution**: Verify S3 bucket permissions and Lambda execution role has S3 access

### Lambda Function Timeout
```
Error: Task timed out after X seconds
```
**Solution**: Increase Lambda function timeout in AWS Console (30-60 seconds)

### API Gateway 403 Error
```
Error: 403 Forbidden
```
**Solution**: Enable CORS on API Gateway and redeploy

---

## AWS Resources Checklist

- [ ] AWS Account configured
- [ ] DynamoDB Table: `login`
- [ ] DynamoDB Table: `music`
- [ ] DynamoDB Table: `subscriptions` (auto-created)
- [ ] S3 Bucket: `group-67-images-bucket`
- [ ] Lambda Functions (5 total)
- [ ] API Gateway REST API
- [ ] IAM Roles with appropriate permissions

---

## Notes

- The application uses **plain text passwords** for demonstration purposes. For production, implement proper password hashing.
- The API Gateway URL must be updated in `app.py` after deployment.
- Ensure all AWS resources are in the same region (`us-west-2`).
- S3 presigned URLs expire after 1 hour for security.

---

## License

This project is for educational purposes as part of RMIT University coursework.

