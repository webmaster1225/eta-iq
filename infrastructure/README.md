# Infrastructure Deployment Guide

This directory contains scripts and configuration files for deploying the Financial Document Processing Pipeline to Google Cloud Platform.

## Prerequisites

1. **Google Cloud SDK**: Install and configure the `gcloud` CLI
2. **GCP Project**: Create a new GCP project or use an existing one
3. **Billing**: Ensure billing is enabled for your GCP project
4. **Permissions**: You need the following IAM roles:
   - Project Editor
   - Cloud Functions Admin
   - Cloud Run Admin
   - Storage Admin
   - Firestore Admin
   - Document AI Admin
   - Vertex AI Admin

## Quick Deployment

1. **Clone the repository and navigate to the infrastructure directory**:
   ```bash
   cd infrastructure
   ```

2. **Make the deployment script executable**:
   ```bash
   chmod +x deploy.sh
   ```

3. **Run the deployment script**:
   ```bash
   ./deploy.sh YOUR_PROJECT_ID us-central1
   ```

   Replace `YOUR_PROJECT_ID` with your actual GCP project ID.

## What Gets Deployed

The deployment script creates the following resources:

### Core Services
- **Cloud Storage Bucket**: Stores uploaded documents
- **Firestore Database**: Stores processing results and metadata
- **Document AI Processor**: Extracts text and tables from documents
- **Cloud Function**: Processes documents when uploaded to storage
- **Cloud Run Service**: Web interface for testing and interaction

### APIs Enabled
- Cloud Functions API
- Cloud Run API
- Cloud Storage API
- Firestore API
- Document AI API
- Vertex AI API
- Cloud Build API

## Configuration

### Environment Variables
The following environment variables are automatically set during deployment:

- `GOOGLE_CLOUD_PROJECT`: Your GCP project ID
- `LOCATION`: GCP region (default: us-central1)
- `PROCESSOR_ID`: Document AI processor ID
- `BUCKET_NAME`: Cloud Storage bucket name

### Customization
You can customize the deployment by modifying these variables in `deploy.sh`:

```bash
PROJECT_ID="your-project-id"
REGION="us-central1"
BUCKET_NAME="${PROJECT_ID}-financial-docs"
SERVICE_NAME="financial-processor"
```

## Post-Deployment

After successful deployment, you'll receive:

1. **Web Interface URL**: Access the document upload interface
2. **Storage Bucket Name**: For direct file uploads
3. **Document AI Processor ID**: For API integration

## Testing the System

1. **Access the web interface** using the provided URL
2. **Upload a test document** (PDF, Excel, Word, or PowerPoint)
3. **View the results** in ETA IQ format
4. **Download the JSON output** for integration

## Monitoring and Logs

### Cloud Function Logs
```bash
gcloud functions logs read process-document --limit 50
```

### Cloud Run Logs
```bash
gcloud run services logs read financial-processor --region=us-central1
```

### Storage Bucket Activity
```bash
gsutil ls -L gs://YOUR_PROJECT_ID-financial-docs
```

## Troubleshooting

### Common Issues

1. **API Not Enabled**:
   ```bash
   gcloud services enable documentai.googleapis.com
   ```

2. **Insufficient Permissions**:
   - Ensure your account has the required IAM roles
   - Check project-level permissions

3. **Document AI Processor Creation Failed**:
   - Verify Document AI API is enabled
   - Check regional availability for Document AI

4. **Cloud Run Deployment Failed**:
   - Check build logs: `gcloud builds list`
   - Verify source code is in the correct directory

### Getting Help

1. **Check deployment logs** for specific error messages
2. **Verify all APIs are enabled** in the GCP Console
3. **Ensure billing is enabled** for your project
4. **Check IAM permissions** for your account

## Cleanup

To remove all deployed resources:

```bash
# Delete Cloud Run service
gcloud run services delete financial-processor --region=us-central1

# Delete Cloud Function
gcloud functions delete process-document --region=us-central1

# Delete Storage bucket
gsutil rm -r gs://YOUR_PROJECT_ID-financial-docs

# Delete Firestore database (manual step required in console)
```

## Security Considerations

- The web interface is deployed with `--allow-unauthenticated` for testing
- For production, implement proper authentication
- Consider VPC networking for enhanced security
- Enable audit logging for compliance requirements

## Cost Optimization

- Cloud Run scales to zero when not in use
- Cloud Functions are pay-per-invocation
- Storage costs are minimal for document storage
- Document AI charges per page processed

## Next Steps

1. **Integrate with your existing systems** using the JSON API
2. **Customize the ML classification** for your specific use cases
3. **Add authentication** for production deployment
4. **Set up monitoring and alerting** for production workloads