#!/bin/bash

# Financial Document Processing Pipeline Deployment Script
# This script sets up the complete GCP infrastructure

set -e

# Configuration
PROJECT_ID=${1:-"your-project-id"}
REGION=${2:-"us-central1"}
BUCKET_NAME="${PROJECT_ID}-financial-docs"
SERVICE_NAME="financial-processor"

echo "🚀 Deploying Financial Document Processing Pipeline"
echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo "Bucket: $BUCKET_NAME"

# Set the project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "📡 Enabling required APIs..."
gcloud services enable \
    cloudfunctions.googleapis.com \
    run.googleapis.com \
    storage.googleapis.com \
    firestore.googleapis.com \
    documentai.googleapis.com \
    aiplatform.googleapis.com \
    cloudbuild.googleapis.com

# Create Cloud Storage bucket
echo "🪣 Creating Cloud Storage bucket..."
gsutil mb -p $PROJECT_ID -c STANDARD -l $REGION gs://$BUCKET_NAME || echo "Bucket already exists"

# Set bucket permissions
gsutil iam ch allUsers:objectViewer gs://$BUCKET_NAME

# Create Firestore database
echo "🔥 Setting up Firestore..."
gcloud firestore databases create --region=$REGION --type=firestore-native || echo "Firestore already exists"

# Create Document AI processor
echo "📄 Creating Document AI processor..."
PROCESSOR_ID=$(gcloud documentai processors create \
    --location=$REGION \
    --display-name="Financial Document Processor" \
    --type=FORM_PARSER_PROCESSOR \
    --format="value(name)" | sed 's/.*processors\///')

echo "Document AI Processor ID: $PROCESSOR_ID"

# Deploy Cloud Function
echo "☁️ Deploying Cloud Function..."
cd ../src/cloud_functions
gcloud functions deploy process-document \
    --runtime python39 \
    --trigger-bucket $BUCKET_NAME \
    --entry-point process_document \
    --memory 512MB \
    --timeout 540s \
    --set-env-vars PROJECT_ID=$PROJECT_ID,LOCATION=$REGION,PROCESSOR_ID=$PROCESSOR_ID,BUCKET_NAME=$BUCKET_NAME

# Deploy web interface to Cloud Run
echo "🏃 Deploying web interface to Cloud Run..."
cd ../web_interface

# Create Dockerfile if it doesn't exist
cat > Dockerfile << EOF
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=8080
ENV GOOGLE_CLOUD_PROJECT=$PROJECT_ID
ENV LOCATION=$REGION
ENV PROCESSOR_ID=$PROCESSOR_ID
ENV BUCKET_NAME=$BUCKET_NAME

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
EOF

# Create requirements.txt
cat > requirements.txt << EOF
Flask==2.3.3
google-cloud-storage==2.10.0
google-cloud-firestore==2.12.0
google-cloud-documentai==2.20.1
google-cloud-aiplatform==1.34.0
pandas==2.0.3
openpyxl==3.1.2
gunicorn==21.2.0
Werkzeug==2.3.7
EOF

# Build and deploy to Cloud Run
gcloud run deploy $SERVICE_NAME \
    --source . \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 3600 \
    --set-env-vars PROJECT_ID=$PROJECT_ID,LOCATION=$REGION,PROCESSOR_ID=$PROCESSOR_ID,BUCKET_NAME=$BUCKET_NAME

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")

echo "✅ Deployment complete!"
echo ""
echo "🌐 Web Interface: $SERVICE_URL"
echo "🪣 Storage Bucket: gs://$BUCKET_NAME"
echo "📄 Document AI Processor: $PROCESSOR_ID"
echo ""
echo "📋 Next steps:"
echo "1. Upload financial documents through the web interface"
echo "2. View processed results in ETA IQ format"
echo "3. Download JSON output for integration"
echo ""
echo "💡 Test the system by uploading a sample financial document!"

cd ../../infrastructure