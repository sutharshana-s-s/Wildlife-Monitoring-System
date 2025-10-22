"""
Helper Script: Organize Audio Files by Category
Moves audio files from sounds/sounds/ into categorized subdirectories
"""

from services.supabase_storage import storage_manager
import os
from collections import defaultdict

def get_user_category(filename):
    """Ask user to categorize each audio file"""
    print(f"\n🎵 File: {filename}")
    print("Categories:")
    print("  1. Birds (calls, chirps, songs)")
    print("  2. Insects (buzzing, clicking)")
    print("  3. Mammals (growls, howls, calls)")
    print("  4. Reptiles (hisses, rustling)")
    print("  5. Amphibians (croaks, calls)")
    print("  6. Other/Unknown")
    print("  s. Skip this file")
    
    choice = input("Select category (1-6, or 's' to skip): ").strip()
    
    category_map = {
        '1': 'birds',
        '2': 'insects',
        '3': 'mammals',
        '4': 'reptiles',
        '5': 'amphibians',
        '6': 'other'
    }
    
    return category_map.get(choice, None)

def auto_categorize(filename):
    """Attempt to auto-categorize based on filename"""
    filename_lower = filename.lower()
    
    # Birds
    if any(word in filename_lower for word in ['bird', 'chirp', 'tweet', 'song', 'call']):
        return 'birds'
    
    # Insects
    if any(word in filename_lower for word in ['insect', 'buzz', 'cricket', 'bee', 'fly']):
        return 'insects'
    
    # Mammals
    if any(word in filename_lower for word in ['mammal', 'growl', 'howl', 'bark', 'roar', 'lion', 'tiger', 'wolf', 'deer']):
        return 'mammals'
    
    # Reptiles
    if any(word in filename_lower for word in ['reptile', 'snake', 'hiss', 'lizard']):
        return 'reptiles'
    
    # Amphibians
    if any(word in filename_lower for word in ['amphibian', 'frog', 'toad', 'croak']):
        return 'amphibians'
    
    return None

def organize_audio_files(mode='interactive'):
    """
    Organize audio files into categories
    mode: 'interactive' - ask user for each file
          'auto' - use filename-based categorization
          'batch' - show all files and let user decide
    """
    print("\n" + "="*60)
    print("🗂️  AUDIO FILE ORGANIZER")
    print("="*60)
    
    # Get all audio files from sounds/sounds path
    print(f"\n📥 Fetching audio files from {storage_manager.SOUNDS_BUCKET}/{storage_manager.SOUNDS_PATH}...")
    
    try:
        files = storage_manager.list_files(storage_manager.SOUNDS_BUCKET, storage_manager.SOUNDS_PATH)
        audio_files = []
        
        for file_info in files:
            if isinstance(file_info, dict):
                filename = file_info.get('name', '')
            else:
                filename = getattr(file_info, 'name', '')
            
            if filename.lower().endswith('.wav'):
                audio_files.append(filename)
        
        print(f"✅ Found {len(audio_files)} audio files")
        
        if not audio_files:
            print("❌ No audio files found. Exiting.")
            return
        
        # Categorize files
        categorized = defaultdict(list)
        skipped = []
        
        if mode == 'auto':
            print("\n🤖 Auto-categorizing based on filenames...")
            for filename in audio_files:
                category = auto_categorize(filename)
                if category:
                    categorized[category].append(filename)
                else:
                    categorized['other'].append(filename)
                    print(f"  ℹ️  Couldn't auto-categorize: {filename} → other")
        
        elif mode == 'interactive':
            print("\n👤 Interactive mode - you'll categorize each file")
            for i, filename in enumerate(audio_files, 1):
                print(f"\n[{i}/{len(audio_files)}]")
                category = get_user_category(filename)
                if category:
                    categorized[category].append(filename)
                else:
                    skipped.append(filename)
        
        elif mode == 'batch':
            print("\n📋 All files:")
            for i, filename in enumerate(audio_files, 1):
                print(f"  {i}. {filename}")
            
            print("\nEnter categorization in format: filename:category")
            print("Example: audio1.wav:birds, audio2.wav:insects")
            print("Or type 'auto' to use automatic categorization")
            print("Or type 'interactive' to switch to interactive mode")
            
            user_input = input("\nYour choice: ").strip()
            
            if user_input.lower() == 'auto':
                return organize_audio_files('auto')
            elif user_input.lower() == 'interactive':
                return organize_audio_files('interactive')
            else:
                # Parse batch input
                entries = user_input.split(',')
                for entry in entries:
                    parts = entry.strip().split(':')
                    if len(parts) == 2:
                        filename, category = parts
                        filename = filename.strip()
                        category = category.strip()
                        if filename in audio_files:
                            categorized[category].append(filename)
        
        # Show summary
        print("\n" + "="*60)
        print("📊 CATEGORIZATION SUMMARY")
        print("="*60)
        for category, files in sorted(categorized.items()):
            print(f"  {category}: {len(files)} files")
        if skipped:
            print(f"  Skipped: {len(skipped)} files")
        
        # Confirm
        print("\n" + "="*60)
        confirm = input("Proceed with moving files? (yes/no): ").strip().lower()
        
        if confirm not in ['yes', 'y']:
            print("❌ Operation cancelled")
            return
        
        # Move files
        print("\n📤 Moving files to new locations...")
        moved_count = 0
        
        for category, files in categorized.items():
            for filename in files:
                try:
                    # Download file
                    old_path = f"{storage_manager.SOUNDS_PATH}/{filename}"
                    data = storage_manager.download_file_to_memory(
                        storage_manager.SOUNDS_BUCKET,
                        old_path
                    )
                    
                    if data:
                        # Upload to new location
                        new_path = f"{storage_manager.SOUNDS_PATH}/{category}/{filename}"
                        success = storage_manager.upload_from_memory(
                            storage_manager.SOUNDS_BUCKET,
                            data,
                            new_path,
                            'audio/wav'
                        )
                        
                        if success:
                            # Delete old file
                            storage_manager.delete_file(
                                storage_manager.SOUNDS_BUCKET,
                                old_path
                            )
                            moved_count += 1
                            print(f"  ✅ {filename} → {category}/")
                        else:
                            print(f"  ❌ Failed to upload: {filename}")
                    else:
                        print(f"  ❌ Failed to download: {filename}")
                
                except Exception as e:
                    print(f"  ❌ Error moving {filename}: {e}")
        
        print("\n" + "="*60)
        print(f"✅ Successfully moved {moved_count}/{len(sum(categorized.values(), []))} files")
        print("="*60)
        
        print("\n🎉 Files organized! Now run:")
        print("   python train_with_supabase.py")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main function"""
    print("\n" + "="*60)
    print("🗂️  WILDLIFE AUDIO FILE ORGANIZER")
    print("="*60)
    
    print("\nThis script helps you organize your audio files into categories.")
    print("Choose a mode:")
    print()
    print("1. Interactive - Manually categorize each file (recommended for accuracy)")
    print("2. Auto - Automatically categorize based on filename")
    print("3. Batch - Provide categorization in bulk")
    print()
    
    choice = input("Select mode (1-3): ").strip()
    
    mode_map = {
        '1': 'interactive',
        '2': 'auto',
        '3': 'batch'
    }
    
    mode = mode_map.get(choice, 'interactive')
    
    organize_audio_files(mode)

if __name__ == "__main__":
    main()
