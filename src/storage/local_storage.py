"""
Local file storage adapter for development and testing
"""
import os
import shutil
from typing import Optional, BinaryIO
from datetime import datetime
import uuid

class LocalStorageClient:
    """Local file storage client that mimics Google Cloud Storage interface"""
    
    def __init__(self, base_path: str = "local_storage"):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)
    
    def bucket(self, bucket_name: str):
        """Return a bucket object"""
        return LocalBucket(self.base_path, bucket_name)

class LocalBucket:
    """Local bucket that mimics Google Cloud Storage bucket"""
    
    def __init__(self, base_path: str, bucket_name: str):
        self.base_path = base_path
        self.bucket_name = bucket_name
        self.bucket_path = os.path.join(base_path, bucket_name)
        os.makedirs(self.bucket_path, exist_ok=True)
    
    def blob(self, blob_name: str):
        """Return a blob object"""
        return LocalBlob(self.bucket_path, blob_name)

class LocalBlob:
    """Local blob that mimics Google Cloud Storage blob"""
    
    def __init__(self, bucket_path: str, blob_name: str):
        self.bucket_path = bucket_path
        self.blob_name = blob_name
        self.file_path = os.path.join(bucket_path, blob_name)
    
    def upload_from_file(self, file_obj: BinaryIO, content_type: Optional[str] = None):
        """Upload file from file object"""
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        
        # Reset file pointer to beginning
        file_obj.seek(0)
        
        # Write file
        with open(self.file_path, 'wb') as f:
            shutil.copyfileobj(file_obj, f)
    
    def download_as_bytes(self) -> bytes:
        """Download blob as bytes"""
        with open(self.file_path, 'rb') as f:
            return f.read()
    
    def exists(self) -> bool:
        """Check if blob exists"""
        return os.path.exists(self.file_path)
    
    def delete(self):
        """Delete the blob"""
        if os.path.exists(self.file_path):
            os.remove(self.file_path)
    
    @property
    def public_url(self) -> str:
        """Return a public URL (for local development, return file path)"""
        return f"file://{os.path.abspath(self.file_path)}"

def get_storage_client(use_local: bool = False):
    """Get storage client - local or Google Cloud"""
    if use_local:
        return LocalStorageClient()
    else:
        from google.cloud import storage
        return storage.Client()