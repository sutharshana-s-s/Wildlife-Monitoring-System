"""
Automatic Retraining Service
Monitors new audio uploads and triggers model retraining when threshold is met
"""

import os
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
import json
from dotenv import load_dotenv

load_dotenv()

class AutoRetrainService:
    def __init__(self):
        self.retrain_threshold = int(os.getenv('RETRAIN_THRESHOLD', '20'))  # Retrain after N new files
        self.check_interval = int(os.getenv('RETRAIN_CHECK_INTERVAL', '300'))  # Check every 5 minutes
        self.last_retrain_time = None
        self.min_retrain_interval = timedelta(hours=1)  # Minimum 1 hour between retrains
        self.new_files_count = 0
        self.is_running = False
        self.retrain_thread = None
        
        # Load last retrain time from file if exists
        self.state_file = "retrain_state.json"
        self.load_state()
    
    def load_state(self):
        """Load retraining state from file"""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    if state.get('last_retrain_time'):
                        self.last_retrain_time = datetime.fromisoformat(state['last_retrain_time'])
                    self.new_files_count = state.get('new_files_count', 0)
                    print(f"✅ Loaded retrain state: {self.new_files_count} new files since last retrain")
        except Exception as e:
            print(f"⚠️ Could not load retrain state: {e}")
    
    def save_state(self):
        """Save retraining state to file"""
        try:
            state = {
                'last_retrain_time': self.last_retrain_time.isoformat() if self.last_retrain_time else None,
                'new_files_count': self.new_files_count
            }
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            print(f"⚠️ Could not save retrain state: {e}")
    
    def increment_new_files(self):
        """Increment counter when new audio is uploaded"""
        self.new_files_count += 1
        self.save_state()
        print(f"📊 New files count: {self.new_files_count}/{self.retrain_threshold}")
        
        # Check if we should trigger retraining
        if self.should_retrain():
            print(f"🔔 Retraining threshold reached!")
            self.trigger_retrain_async()
    
    def should_retrain(self):
        """Check if retraining should be triggered"""
        # Check if threshold is met
        if self.new_files_count < self.retrain_threshold:
            return False
        
        # Check if minimum interval has passed since last retrain
        if self.last_retrain_time:
            time_since_last_retrain = datetime.now() - self.last_retrain_time
            if time_since_last_retrain < self.min_retrain_interval:
                print(f"⏳ Too soon to retrain. Wait {self.min_retrain_interval - time_since_last_retrain}")
                return False
        
        return True
    
    def trigger_retrain_async(self):
        """Trigger retraining in a background thread"""
        if self.is_running:
            print("⚠️ Retraining already in progress")
            return
        
        self.retrain_thread = threading.Thread(target=self._retrain_model, daemon=True)
        self.retrain_thread.start()
        print("🚀 Started background retraining...")
    
    def _retrain_model(self):
        """Execute model retraining"""
        self.is_running = True
        
        try:
            print("\n" + "="*60)
            print("AUTOMATIC MODEL RETRAINING STARTED")
            print(f"Time: {datetime.now().isoformat()}")
            print(f"New files: {self.new_files_count}")
            print("="*60)
            
            # Run the training script
            import subprocess
            import sys
            
            # Use the same Python interpreter that's running this script
            python_executable = sys.executable
            # Get parent directory (server) and then scripts folder
            server_dir = os.path.dirname(os.path.dirname(__file__))
            script_path = os.path.join(server_dir, 'scripts', 'train_with_supabase.py')
            
            result = subprocess.run(
                [python_executable, script_path],
                capture_output=True,
                text=True,
                cwd=server_dir
            )
            
            if result.returncode == 0:
                print("✅ Model retraining completed successfully")
                print(result.stdout)
                
                # Reset counters
                self.new_files_count = 0
                self.last_retrain_time = datetime.now()
                self.save_state()
                
                # Reload the model in the Flask app
                try:
                    from app import reload_model
                    reload_model()
                    print("✅ Model reloaded in Flask app")
                except Exception as e:
                    print(f"⚠️ Could not reload model in Flask app: {e}")
                    print("   Please restart the Flask server to use the new model")
            else:
                print("❌ Model retraining failed")
                print(result.stderr)
                
        except Exception as e:
            print(f"❌ Error during retraining: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.is_running = False
            print("="*60)
    
    def get_status(self):
        """Get current retraining status"""
        return {
            'new_files_count': self.new_files_count,
            'threshold': self.retrain_threshold,
            'last_retrain_time': self.last_retrain_time.isoformat() if self.last_retrain_time else None,
            'is_retraining': self.is_running,
            'next_retrain_ready': self.should_retrain()
        }


# Global instance
auto_retrain_service = AutoRetrainService()
