"""
Supabase Storage Manager for Wildlife Monitoring System
Handles all cloud storage operations for audio files, spectrograms, and datasets
"""

import os
import io
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class SupabaseStorageManager:
    """Manages all Supabase storage operations"""
    
    # Bucket names
    SOUNDS_BUCKET = "audios"  # Raw audio files (existing bucket)
    SOUNDS_PATH = "sounds/sounds"  # Path within audios bucket where files are stored
    SPECTROGRAMS_BUCKET = "spectrograms"  # Generated spectrograms
    BALANCED_DATASET_BUCKET = "balanced-dataset"  # Balanced training data
    SPLIT_DATASET_BUCKET = "split-dataset"  # Train/test split data
    MODELS_BUCKET = "models"  # Trained models
    NEW_AUDIO_BUCKET = "new-audio-inputs"  # New audio for retraining
    
    def __init__(self):
        """Initialize Supabase client"""
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in .env file")
        
        self.client: Client = create_client(supabase_url, supabase_key)
        logger.info("✅ Supabase client initialized")
    
    def create_buckets_if_not_exist(self):
        """Create all required storage buckets if they don't exist"""
        buckets = [
            self.SOUNDS_BUCKET,
            self.SPECTROGRAMS_BUCKET,
            self.BALANCED_DATASET_BUCKET,
            self.SPLIT_DATASET_BUCKET,
            self.MODELS_BUCKET,
            self.NEW_AUDIO_BUCKET
        ]
        
        try:
            # Get existing buckets
            existing_buckets = self.client.storage.list_buckets()
            existing_names = [b.name for b in existing_buckets]
            
            for bucket_name in buckets:
                if bucket_name not in existing_names:
                    try:
                        self.client.storage.create_bucket(
                            bucket_name,
                            options={"public": False}
                        )
                        logger.info(f"✅ Created bucket: {bucket_name}")
                    except Exception as e:
                        logger.warning(f"⚠️ Bucket {bucket_name} may already exist: {e}")
                else:
                    logger.info(f"✓ Bucket already exists: {bucket_name}")
        except Exception as e:
            logger.error(f"❌ Error creating buckets: {e}")
            raise
    
    def list_files(self, bucket: str, path: str = "") -> List[Dict]:
        """List all files in a bucket path"""
        try:
            files = self.client.storage.from_(bucket).list(path)
            return files
        except Exception as e:
            logger.error(f"❌ Error listing files from {bucket}/{path}: {e}")
            return []
    
    def download_file(self, bucket: str, source_path: str, destination_path: str) -> bool:
        """Download a file from Supabase storage to local path"""
        try:
            # Download file
            data = self.client.storage.from_(bucket).download(source_path)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(destination_path), exist_ok=True)
            
            # Save file
            with open(destination_path, 'wb') as f:
                f.write(data)
            
            logger.info(f"✅ Downloaded: {bucket}/{source_path} -> {destination_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error downloading {bucket}/{source_path}: {e}")
            return False
    
    def download_file_to_memory(self, bucket: str, source_path: str) -> Optional[bytes]:
        """Download a file from Supabase storage to memory"""
        try:
            data = self.client.storage.from_(bucket).download(source_path)
            logger.info(f"✅ Downloaded to memory: {bucket}/{source_path}")
            return data
        except Exception as e:
            logger.error(f"❌ Error downloading {bucket}/{source_path}: {e}")
            return None
    
    def upload_file(self, bucket: str, source_path: str, destination_path: str) -> bool:
        """Upload a file from local path to Supabase storage"""
        try:
            with open(source_path, 'rb') as f:
                file_data = f.read()
            
            # Determine content type
            content_type = self._get_content_type(source_path)
            
            self.client.storage.from_(bucket).upload(
                destination_path,
                file_data,
                file_options={"content-type": content_type, "upsert": "true"}
            )
            
            logger.info(f"✅ Uploaded: {source_path} -> {bucket}/{destination_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error uploading {source_path} to {bucket}/{destination_path}: {e}")
            return False
    
    def upload_from_memory(self, bucket: str, file_data: bytes, destination_path: str, 
                          content_type: str = "application/octet-stream") -> bool:
        """Upload file data from memory to Supabase storage"""
        try:
            self.client.storage.from_(bucket).upload(
                destination_path,
                file_data,
                file_options={"content-type": content_type, "upsert": "true"}
            )
            
            logger.info(f"✅ Uploaded to {bucket}/{destination_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error uploading to {bucket}/{destination_path}: {e}")
            return False
    
    def delete_file(self, bucket: str, file_path: str) -> bool:
        """Delete a file from Supabase storage"""
        try:
            self.client.storage.from_(bucket).remove([file_path])
            logger.info(f"✅ Deleted: {bucket}/{file_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error deleting {bucket}/{file_path}: {e}")
            return False
    
    def get_public_url(self, bucket: str, file_path: str) -> str:
        """Get public URL for a file (if bucket is public)"""
        try:
            url = self.client.storage.from_(bucket).get_public_url(file_path)
            return url
        except Exception as e:
            logger.error(f"❌ Error getting public URL for {bucket}/{file_path}: {e}")
            return ""
    
    def download_all_audio_files(self, local_dir: str = "temp_audio") -> List[str]:
        """Download all audio files from sounds bucket at sounds/sounds path"""
        os.makedirs(local_dir, exist_ok=True)
        downloaded_files = []
        
        try:
            # List files from the sounds/sounds path in audios bucket
            files = self.list_files(self.SOUNDS_BUCKET, self.SOUNDS_PATH)
            
            for file_info in files:
                if isinstance(file_info, dict):
                    file_name = file_info.get('name', '')
                else:
                    file_name = getattr(file_info, 'name', '')
                
                if file_name.lower().endswith('.wav'):
                    # Full path in bucket
                    remote_path = f"{self.SOUNDS_PATH}/{file_name}"
                    local_path = os.path.join(local_dir, file_name)
                    if self.download_file(self.SOUNDS_BUCKET, remote_path, local_path):
                        downloaded_files.append(local_path)
            
            logger.info(f"✅ Downloaded {len(downloaded_files)} audio files from {self.SOUNDS_BUCKET}/{self.SOUNDS_PATH}")
            return downloaded_files
        except Exception as e:
            logger.error(f"❌ Error downloading audio files: {e}")
            return downloaded_files
    
    def upload_directory(self, local_dir: str, bucket: str, remote_base_path: str = "") -> int:
        """Upload entire directory to Supabase storage"""
        uploaded_count = 0
        
        for root, dirs, files in os.walk(local_dir):
            for file in files:
                local_path = os.path.join(root, file)
                relative_path = os.path.relpath(local_path, local_dir)
                remote_path = os.path.join(remote_base_path, relative_path).replace("\\", "/")
                
                if self.upload_file(bucket, local_path, remote_path):
                    uploaded_count += 1
        
        logger.info(f"✅ Uploaded {uploaded_count} files from {local_dir} to {bucket}")
        return uploaded_count
    
    def download_directory(self, bucket: str, remote_path: str, local_dir: str) -> int:
        """Download entire directory from Supabase storage"""
        downloaded_count = 0
        
        try:
            files = self.list_files(bucket, remote_path)
            
            for file_info in files:
                if isinstance(file_info, dict):
                    file_name = file_info.get('name', '')
                else:
                    file_name = getattr(file_info, 'name', '')
                
                remote_file_path = f"{remote_path}/{file_name}" if remote_path else file_name
                local_file_path = os.path.join(local_dir, file_name)
                
                if self.download_file(bucket, remote_file_path, local_file_path):
                    downloaded_count += 1
        
            logger.info(f"✅ Downloaded {downloaded_count} files from {bucket}/{remote_path}")
            return downloaded_count
        except Exception as e:
            logger.error(f"❌ Error downloading directory: {e}")
            return downloaded_count
    
    def download_bucket_recursively(self, bucket: str, local_dir: str, remote_base_path: str = "") -> int:
        """
        Recursively download all files and folders from a bucket.
        Preserves the complete folder structure.
        """
        downloaded_count = 0
        
        def download_recursive(current_path: str = ""):
            nonlocal downloaded_count
            
            try:
                items = self.list_files(bucket, current_path)
                
                for item in items:
                    if isinstance(item, dict):
                        item_name = item.get('name', '')
                        item_id = item.get('id', None)
                        # Folders typically don't have an 'id' field or have metadata indicating they're folders
                        is_folder = item_id is None or '.' not in item_name
                    else:
                        item_name = getattr(item, 'name', '')
                        is_folder = not hasattr(item, 'id') or '.' not in item_name
                    
                    if not item_name:
                        continue
                    
                    # Construct paths
                    remote_item_path = f"{current_path}/{item_name}" if current_path else item_name
                    local_item_path = os.path.join(local_dir, remote_item_path)
                    
                    # Check if it's a folder by trying to list its contents
                    try:
                        sub_items = self.list_files(bucket, remote_item_path)
                        if sub_items:  # It's a folder with contents
                            logger.info(f"📁 Found folder: {remote_item_path}")
                            os.makedirs(local_item_path, exist_ok=True)
                            download_recursive(remote_item_path)
                            continue
                    except:
                        pass  # Not a folder, treat as file
                    
                    # It's a file, download it
                    if self.download_file(bucket, remote_item_path, local_item_path):
                        downloaded_count += 1
                        
            except Exception as e:
                logger.error(f"❌ Error in recursive download at {current_path}: {e}")
        
        # Start recursive download
        download_recursive(remote_base_path)
        logger.info(f"✅ Downloaded {downloaded_count} files recursively from {bucket}")
        return downloaded_count
    
    def _get_content_type(self, file_path: str) -> str:
        """Determine content type based on file extension"""
        extension = Path(file_path).suffix.lower()
        content_types = {
            '.wav': 'audio/wav',
            '.mp3': 'audio/mpeg',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.h5': 'application/octet-stream',
            '.tflite': 'application/octet-stream',
            '.json': 'application/json',
        }
        return content_types.get(extension, 'application/octet-stream')
    
    def clear_bucket_path(self, bucket: str, path: str = "") -> int:
        """Clear all files in a bucket path"""
        deleted_count = 0
        
        try:
            files = self.list_files(bucket, path)
            file_paths = []
            
            for file_info in files:
                if isinstance(file_info, dict):
                    file_name = file_info.get('name', '')
                else:
                    file_name = getattr(file_info, 'name', '')
                
                if file_name:
                    file_path = f"{path}/{file_name}" if path else file_name
                    file_paths.append(file_path)
            
            if file_paths:
                self.client.storage.from_(bucket).remove(file_paths)
                deleted_count = len(file_paths)
                logger.info(f"✅ Deleted {deleted_count} files from {bucket}/{path}")
        
        except Exception as e:
            logger.error(f"❌ Error clearing {bucket}/{path}: {e}")
        
        return deleted_count


# Global instance
storage_manager = SupabaseStorageManager()

if __name__ == "__main__":
    # Test the storage manager
    try:
        storage_manager.create_buckets_if_not_exist()
        print("✅ Supabase storage manager is ready!")
    except Exception as e:
        print(f"❌ Error: {e}")
