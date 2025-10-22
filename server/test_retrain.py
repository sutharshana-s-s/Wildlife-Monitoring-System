"""
Quick Model Retraining Test
Simple steps to test if retraining works
"""

import requests
import time

BASE_URL = "http://localhost:5000"

print("\n" + "="*70)
print("🧪 MODEL RETRAINING TEST")
print("="*70)

# Step 1: Check initial status
print("\n📊 STEP 1: Checking initial model status...")
try:
    response = requests.get(f"{BASE_URL}/retrain/status")
    if response.status_code == 200:
        status = response.json()
        print(f"✅ Current new files count: {status.get('new_files_count', 0)}")
        print(f"   Threshold: {status.get('threshold', 20)}")
        print(f"   Is retraining: {status.get('is_retraining', False)}")
        if status.get('model_last_modified'):
            print(f"   Model last modified: {status['model_last_modified']}")
            print(f"   Model age: {status['model_age_hours']:.2f} hours")
        if status.get('current_classes'):
            print(f"   Current classes: {', '.join(status['current_classes'])}")
    else:
        print(f"❌ Failed to get status: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")
    print("⚠️  Make sure Flask server is running: python app.py")
    exit(1)

# Step 2: Login
print("\n👤 STEP 2: Login to get JWT token...")
email = input("Enter your email: ").strip()

try:
    response = requests.post(f"{BASE_URL}/auth/login", json={"email": email})
    if response.status_code == 200:
        token = response.json()['access_token']
        print("✅ Login successful!")
    else:
        print(f"❌ Login failed: {response.json()}")
        exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Step 3: Upload audio files
print("\n📁 STEP 3: Upload audio files...")
audio_file = input("Enter path to audio file: ").strip()

if not audio_file:
    print("❌ No file provided")
    exit(1)

num_uploads = int(input("How many times to upload? (default: 3): ").strip() or "3")

headers = {"Authorization": f"Bearer {token}"}

for i in range(num_uploads):
    try:
        with open(audio_file, 'rb') as f:
            files = {'file': ('test_audio.wav', f, 'audio/wav')}
            response = requests.post(f"{BASE_URL}/predict", headers=headers, files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n  Upload {i+1}/{num_uploads}:")
            print(f"    Predicted: {result['predicted_class']}")
            print(f"    Confidence: {max(result['confidence_scores'][0])*100:.1f}%")
            
            if result.get('retrain_status'):
                rs = result['retrain_status']
                print(f"    Audio saved: {rs.get('audio_saved_to_supabase', False)}")
                print(f"    New files: {rs['new_files_count']}/{rs['retrain_threshold']}")
                print(f"    Retraining: {'🔄 YES' if rs['retraining_triggered'] else '❌ No'}")
        else:
            print(f"  ❌ Upload {i+1} failed: {response.json()}")
        
        time.sleep(0.5)
    except Exception as e:
        print(f"  ❌ Error: {e}")

# Step 4: Check final status
print("\n📊 STEP 4: Checking final status...")
time.sleep(1)

try:
    response = requests.get(f"{BASE_URL}/retrain/status")
    if response.status_code == 200:
        status = response.json()
        print(f"✅ New files count: {status.get('new_files_count', 0)}/{status.get('threshold', 20)}")
        print(f"   Is retraining: {status.get('is_retraining', False)}")
        print(f"   Ready to retrain: {status.get('next_retrain_ready', False)}")
except Exception as e:
    print(f"❌ Error: {e}")

# Step 5: Manual trigger (if not automatic)
print("\n🚀 STEP 5: Trigger retraining...")
trigger = input("Trigger manual retraining? (y/n): ").strip().lower()

if trigger == 'y':
    try:
        response = requests.post(f"{BASE_URL}/retrain/trigger", headers=headers)
        if response.status_code == 202:
            print("✅ Retraining started in background!")
            print("   Check server console for progress...")
            
            # Monitor progress
            print("\n⏳ Monitoring retraining progress...")
            print("   (This may take several minutes...)")
            
            while True:
                time.sleep(10)
                response = requests.get(f"{BASE_URL}/retrain/status")
                if response.status_code == 200:
                    status = response.json()
                    if not status.get('is_retraining', False):
                        print("\n✅ RETRAINING COMPLETED!")
                        print(f"   Model age: {status.get('model_age_hours', 0):.2f} hours")
                        print(f"   Last retrain: {status.get('last_retrain_time', 'N/A')}")
                        break
                    else:
                        print(".", end="", flush=True)
        else:
            print(f"❌ Failed to trigger retraining: {response.json()}")
    except KeyboardInterrupt:
        print("\n\n⏹️  Monitoring stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "="*70)
print("✅ TEST COMPLETE!")
print("="*70)
print("\nTo verify retraining worked:")
print("1. Check server console logs for training output")
print("2. Run: python scripts/check_model_status.py")
print("3. Model file should have recent timestamp")
print("="*70 + "\n")
