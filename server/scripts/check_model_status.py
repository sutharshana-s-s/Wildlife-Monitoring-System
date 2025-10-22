"""
Check Model Retraining Status
Simple script to verify if the model has been retrained
"""

import os
import json
from datetime import datetime
from pathlib import Path

def check_model_status():
    """Check the current status of the model and retraining"""
    
    print("\n" + "="*70)
    print("🔍 MODEL RETRAINING STATUS CHECK")
    print("="*70)
    
    # Check model file
    model_path = "models/wildlife_model.h5"
    class_labels_path = "models/class_labels.json"
    retrain_state_path = "retrain_state.json"
    
    print("\n📁 FILE STATUS:")
    print("-" * 70)
    
    # 1. Check if model exists
    if os.path.exists(model_path):
        mod_time = os.path.getmtime(model_path)
        mod_datetime = datetime.fromtimestamp(mod_time)
        file_size_mb = os.path.getsize(model_path) / (1024 * 1024)
        age_hours = (datetime.now() - mod_datetime).total_seconds() / 3600
        age_minutes = (datetime.now() - mod_datetime).total_seconds() / 60
        
        print(f"✅ Model File: {model_path}")
        print(f"   Last Modified: {mod_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Age: {age_hours:.2f} hours ({age_minutes:.1f} minutes)")
        print(f"   Size: {file_size_mb:.2f} MB")
    else:
        print(f"❌ Model File NOT FOUND: {model_path}")
    
    print()
    
    # 2. Check class labels
    if os.path.exists(class_labels_path):
        with open(class_labels_path, 'r') as f:
            class_labels = json.load(f)
        
        labels_mod_time = os.path.getmtime(class_labels_path)
        labels_datetime = datetime.fromtimestamp(labels_mod_time)
        
        print(f"✅ Class Labels: {class_labels_path}")
        print(f"   Last Modified: {labels_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Classes: {', '.join(class_labels)}")
        print(f"   Number of Classes: {len(class_labels)}")
    else:
        print(f"❌ Class Labels NOT FOUND: {class_labels_path}")
    
    print()
    
    # 3. Check retrain state
    if os.path.exists(retrain_state_path):
        with open(retrain_state_path, 'r') as f:
            retrain_state = json.load(f)
        
        print(f"✅ Retrain State: {retrain_state_path}")
        print(f"   New Files Count: {retrain_state.get('new_files_count', 0)}")
        
        if retrain_state.get('last_retrain_time'):
            last_retrain = datetime.fromisoformat(retrain_state['last_retrain_time'])
            time_since_retrain = datetime.now() - last_retrain
            hours_since = time_since_retrain.total_seconds() / 3600
            minutes_since = time_since_retrain.total_seconds() / 60
            
            print(f"   Last Retrain: {last_retrain.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Time Since: {hours_since:.2f} hours ({minutes_since:.1f} minutes ago)")
        else:
            print(f"   Last Retrain: Never")
    else:
        print(f"⚠️  Retrain State NOT FOUND: {retrain_state_path}")
        print(f"   (File will be created after first prediction)")
    
    print()
    
    # 4. Check training artifacts
    training_artifacts = [
        "models/training_history.json",
        "models/classification_report.txt"
    ]
    
    print("📊 TRAINING ARTIFACTS:")
    print("-" * 70)
    
    for artifact in training_artifacts:
        if os.path.exists(artifact):
            art_mod_time = os.path.getmtime(artifact)
            art_datetime = datetime.fromtimestamp(art_mod_time)
            print(f"✅ {artifact}")
            print(f"   Last Modified: {art_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print(f"❌ {artifact} - NOT FOUND")
    
    print()
    
    # 5. Compare timestamps
    print("🕐 TIMESTAMP COMPARISON:")
    print("-" * 70)
    
    if os.path.exists(model_path) and os.path.exists(retrain_state_path):
        model_time = os.path.getmtime(model_path)
        
        with open(retrain_state_path, 'r') as f:
            retrain_state = json.load(f)
        
        if retrain_state.get('last_retrain_time'):
            retrain_time = datetime.fromisoformat(retrain_state['last_retrain_time']).timestamp()
            
            # Model should be created around the same time as last retrain
            time_diff_minutes = abs(model_time - retrain_time) / 60
            
            if time_diff_minutes < 10:  # Within 10 minutes
                print(f"✅ Model was likely created during last retrain")
                print(f"   Time difference: {time_diff_minutes:.1f} minutes")
            else:
                print(f"⚠️  Model timestamp doesn't match last retrain time")
                print(f"   Time difference: {time_diff_minutes:.1f} minutes")
                print(f"   Model may be from a previous training session")
    
    print()
    
    # 6. Summary
    print("📋 SUMMARY:")
    print("-" * 70)
    
    has_model = os.path.exists(model_path)
    has_labels = os.path.exists(class_labels_path)
    has_state = os.path.exists(retrain_state_path)
    
    if has_model and has_labels:
        model_age_hours = (datetime.now() - datetime.fromtimestamp(os.path.getmtime(model_path))).total_seconds() / 3600
        
        if model_age_hours < 1:
            print("✅ Model is VERY RECENT (< 1 hour old)")
            print("   ➜ Likely just retrained!")
        elif model_age_hours < 24:
            print(f"✅ Model is recent ({model_age_hours:.1f} hours old)")
        else:
            print(f"⚠️  Model is {model_age_hours:.1f} hours old")
            print("   Consider retraining with new data")
        
        if has_state:
            with open(retrain_state_path, 'r') as f:
                retrain_state = json.load(f)
            
            new_count = retrain_state.get('new_files_count', 0)
            if new_count > 0:
                print(f"📊 {new_count} new files added since last retrain")
            else:
                print("📊 No new files since last retrain")
    else:
        print("❌ Model or class labels missing")
        print("   Run: python train_with_supabase.py")
    
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        check_model_status()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
