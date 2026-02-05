"""
Main Cloud Function for document processing pipeline
"""
import json
import logging
from google.cloud import storage, firestore
from google.cloud import documentai
from flask import Request
import functions_framework

# Initialize clients
storage_client = storage.Client()
firestore_client = firestore.Client()
documentai_client = documentai.DocumentProcessorServiceClient()

@functions_framework.cloud_event
def process_document(cloud_event):
    """
    Triggered when a document is uploaded to Cloud Storage
    """
    try:
        # Extract file info from cloud event
        bucket_name = cloud_event.data["bucket"]
        file_name = cloud_event.data["name"]
        
        logging.info(f"Processing document: {file_name} from bucket: {bucket_name}")
        
        # Download document from storage
        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(file_name)
        document_content = blob.download_as_bytes()
        
        # Process document based on file type
        if file_name.lower().endswith('.pdf'):
            extracted_data = process_pdf(document_content, file_name)
        elif file_name.lower().endswith(('.xlsx', '.xls')):
            extracted_data = process_excel(document_content, file_name)
        else:
            extracted_data = process_generic_document(document_content, file_name)
        
        # Store results in Firestore
        doc_ref = firestore_client.collection('processed_documents').document()
        doc_ref.set({
            'file_name': file_name,
            'bucket_name': bucket_name,
            'extracted_data': extracted_data,
            'status': 'processed',
            'timestamp': firestore.SERVER_TIMESTAMP
        })
        
        logging.info(f"Successfully processed {file_name}")
        
    except Exception as e:
        logging.error(f"Error processing document: {str(e)}")
        raise

def process_pdf(content, filename):
    """Process PDF documents using Document AI"""
    # Implementation for PDF processing
    return {"type": "pdf", "filename": filename, "status": "extracted"}

def process_excel(content, filename):
    """Process Excel documents"""
    # Implementation for Excel processing
    return {"type": "excel", "filename": filename, "status": "extracted"}

def process_generic_document(content, filename):
    """Process other document types"""
    # Implementation for generic document processing
    return {"type": "generic", "filename": filename, "status": "extracted"}