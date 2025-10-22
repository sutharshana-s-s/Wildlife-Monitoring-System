"""
Setup Supabase Storage
Creates all necessary buckets and verifies configuration
"""

import os
import sys
from dotenv import load_dotenv

def check_environment():
    """Check if environment variables are set"""
    load_dotenv()
    
    required_vars = ['SUPABASE_URL', 'SUPABASE_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n📝 Please add these to your .env file:")
        print("   SUPABASE_URL=https://your-project.supabase.co")
        print("   SUPABASE_KEY=your-anon-or-service-key")
        print("   SUPABASE_SERVICE_KEY=your-service-role-key (optional)")
        return False
    
    print("✅ Environment variables configured")
    return True


def setup_buckets():
    """Create all necessary Supabase storage buckets"""
    try:
        from services.supabase_storage import storage_manager
        
        print("\n🔧 Setting up Supabase storage buckets...")
        storage_manager.create_buckets_if_not_exist()
        
        # Verify buckets were created
        print("\n✅ Verifying buckets...")
        buckets_to_check = [
            storage_manager.SOUNDS_BUCKET,
            storage_manager.SPECTROGRAMS_BUCKET,
            storage_manager.BALANCED_DATASET_BUCKET,
            storage_manager.SPLIT_DATASET_BUCKET,
            storage_manager.MODELS_BUCKET,
            storage_manager.NEW_AUDIO_BUCKET
        ]
        
        for bucket in buckets_to_check:
            try:
                files = storage_manager.list_files(bucket)
                file_count = len(files) if files else 0
                print(f"   ✓ {bucket}: {file_count} files")
            except Exception as e:
                print(f"   ⚠️  {bucket}: Error accessing - {e}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error importing supabase_storage: {e}")
        print("\n💡 Make sure you've installed the requirements:")
        print("   pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Error setting up buckets: {e}")
        return False


def test_upload_download():
    """Test upload and download functionality"""
    try:
        from services.supabase_storage import storage_manager
        import tempfile
        
        print("\n🧪 Testing upload/download functionality...")
        
        # Create a test file
        test_content = b"This is a test file for Wildlife Monitoring System"
        test_filename = "test_file.txt"
        
        # Upload test file
        print("   📤 Testing upload...")
        success = storage_manager.upload_from_memory(
            storage_manager.SOUNDS_BUCKET,
            test_content,
            test_filename,
            "text/plain"
        )
        
        if not success:
            print("   ❌ Upload test failed")
            return False
        
        print("   ✅ Upload successful")
        
        # Download test file
        print("   📥 Testing download...")
        downloaded = storage_manager.download_file_to_memory(
            storage_manager.SOUNDS_BUCKET,
            test_filename
        )
        
        if not downloaded:
            print("   ❌ Download test failed")
            return False
        
        if downloaded != test_content:
            print("   ❌ Downloaded content doesn't match uploaded content")
            return False
        
        print("   ✅ Download successful")
        
        # Cleanup test file
        print("   🧹 Cleaning up test file...")
        storage_manager.delete_file(storage_manager.SOUNDS_BUCKET, test_filename)
        print("   ✅ Cleanup successful")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Test failed: {e}")
        return False


def show_next_steps():
    """Show next steps for the user"""
    print("\n" + "="*60)
    print("SETUP COMPLETE!")
    print("="*60)
    print("\n📋 Next Steps:")
    print("\n1. Upload your audio files to the 'sounds' bucket:")
    print("   - Use Supabase Dashboard: Storage → sounds → Upload")
    print("   - Or use Python: storage_manager.upload_file(...)")
    print("   - Organize in folders: birds/, insects/, mammals/, etc.")
    
    print("\n2. Run the training pipeline:")
    print("   python train_with_supabase.py")
    
    print("\n3. Start the Flask API:")
    print("   python app.py")
    
    print("\n4. For continuous learning, upload new audio to 'new-audio-inputs' bucket")
    print("   and run: python auto_classify_retrain_supabase.py")
    
    print("\n📖 For detailed instructions, see: SUPABASE_STORAGE_GUIDE.md")
    print("="*60 + "\n")


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("WILDLIFE MONITORING - SUPABASE STORAGE SETUP")
    print("="*60)
    
    # Step 1: Check environment
    if not check_environment():
        sys.exit(1)
    
    # Step 2: Setup buckets
    if not setup_buckets():
        sys.exit(1)
    
    # Step 3: Test functionality
    if not test_upload_download():
        print("\n⚠️  Warning: Upload/Download test failed")
        print("   The buckets are created, but there may be permission issues")
        print("   Check your Supabase bucket policies in the dashboard")
    
    # Step 4: Show next steps
    show_next_steps()


if __name__ == "__main__":
    main()
