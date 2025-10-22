"""
Upload organized audio files to Supabase storage
This script helps you upload audio files to Supabase with proper folder structure
for multi-class classification (each class in its own subfolder).
"""

import os
from pathlib import Path
from supabase import create_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
# Use SERVICE_KEY to bypass RLS policies for uploads
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_KEY")
BUCKET_NAME = "audios"

def upload_organized_audios(local_data_folder):
    """
    Upload entire folder structure to Supabase preserving all subfolders and files.
    
    This will recursively upload all files, maintaining the complete folder structure.
    
    Args:
        local_data_folder: Path to local folder to upload
    """
    
    # Initialize Supabase client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    local_path = Path(local_data_folder)
    
    if not local_path.exists():
        print(f"❌ Error: Folder '{local_data_folder}' does not exist")
        return
    
    print(f"📁 Scanning folder: {local_data_folder}")
    print()
    
    # Get all files recursively
    all_files = []
    for file_path in local_path.rglob('*'):
        if file_path.is_file():
            all_files.append(file_path)
    
    if not all_files:
        print(f"❌ Error: No files found in '{local_data_folder}'")
        return
    
    print(f"� Found {len(all_files)} files to upload")
    print()
    
    total_uploaded = 0
    total_skipped = 0
    total_errors = 0
    
    # Upload each file
    for file_path in all_files:
        try:
            # Calculate relative path from base folder
            relative_path = file_path.relative_to(local_path)
            
            # Convert to forward slashes for Supabase
            supabase_path = str(relative_path).replace('\\', '/')
            
            # Determine content type based on extension
            ext = file_path.suffix.lower()
            if ext in ['.wav', '.mp3', '.flac', '.ogg', '.m4a']:
                content_type = f"audio/{ext[1:]}"
            elif ext in ['.png', '.jpg', '.jpeg']:
                content_type = f"image/{ext[1:]}"
            else:
                content_type = "application/octet-stream"
            
            # Read file content
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Upload to Supabase
            supabase.storage.from_(BUCKET_NAME).upload(
                supabase_path,
                file_content,
                file_options={"content-type": content_type}
            )
            
            print(f"✅ Uploaded: {supabase_path}")
            total_uploaded += 1
            
        except Exception as e:
            error_msg = str(e)
            if "Duplicate" in error_msg or "already exists" in error_msg:
                print(f"⚠️  Already exists: {supabase_path}")
                total_skipped += 1
            else:
                print(f"❌ Error uploading {file_path.name}: {e}")
                total_errors += 1
    
    print()
    print("=" * 60)
    print(f"✅ Upload complete!")
    print(f"   Total uploaded: {total_uploaded}")
    print(f"   Total skipped: {total_skipped}")
    print(f"   Total errors: {total_errors}")
    print("=" * 60)


def delete_all_files_in_bucket():
    """
    Delete all files in the Supabase bucket (use with caution!)
    This is useful if you want to start fresh.
    """
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    print("⚠️  WARNING: This will delete ALL files in the bucket!")
    confirm = input("Type 'DELETE' to confirm: ")
    
    if confirm != "DELETE":
        print("❌ Cancelled")
        return
    
    try:
        # List all files
        files = supabase.storage.from_(BUCKET_NAME).list()
        
        if not files:
            print("✅ Bucket is already empty")
            return
        
        print(f"Found {len(files)} items to delete...")
        
        # Delete each file/folder
        for file_obj in files:
            try:
                file_path = file_obj['name']
                supabase.storage.from_(BUCKET_NAME).remove([file_path])
                print(f"   ✅ Deleted: {file_path}")
            except Exception as e:
                print(f"   ❌ Error deleting {file_path}: {e}")
        
        print("✅ Cleanup complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main function with menu options"""
    
    print("=" * 60)
    print("🎵 Supabase Audio Upload Tool")
    print("=" * 60)
    print()
    print("Options:")
    print("1. Upload organized audio files")
    print("2. Delete all files in bucket (start fresh)")
    print("3. Exit")
    print()
    
    choice = input("Enter your choice (1-3): ").strip()
    
    if choice == "1":
        print()
        print("Enter the path to your local data folder containing class subfolders.")
        print("Example: data/ or cnn_dataset_balanced/")
        print()
        folder_path = input("Folder path: ").strip()
        
        if not folder_path:
            print("❌ No path provided")
            return
        
        print()
        upload_organized_audios(folder_path)
        
    elif choice == "2":
        print()
        delete_all_files_in_bucket()
        
    elif choice == "3":
        print("👋 Goodbye!")
        
    else:
        print("❌ Invalid choice")


if __name__ == "__main__":
    main()
