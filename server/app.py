from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import os
import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from PIL import Image
import tensorflow as tf
import uuid
from dotenv import load_dotenv
from datetime import datetime

def safe_isoformat(date_value):
    """Safely convert datetime to ISO format string"""
    if date_value is None:
        return None
    if isinstance(date_value, str):
        # If it's already a string, return as-is (SQLite stores as string)
        return date_value
    if hasattr(date_value, 'isoformat'):
        # If it's a datetime object, convert to ISO format
        return date_value.isoformat()
    return str(date_value)

def safe_json_parse(json_value):
    """Safely parse JSON string or return as-is if already parsed"""
    if json_value is None:
        return []
    if isinstance(json_value, str):
        try:
            import json
            return json.loads(json_value)
        except:
            return []
    return json_value

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))

# Initialize extensions
jwt = JWTManager(app)
CORS(app, origins=os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(','))

# Initialize database
try:
    from services.database import db
    db.create_tables()
    print("✅ Database initialized successfully")
except Exception as e:
    print(f"⚠️ Database initialization error: {e}")
    print("⚠️ Continuing without database...")

# Import auth service
try:
    from services.auth import AuthService
    print("✅ Authentication service loaded")
except Exception as e:
    print(f"⚠️ Auth service error: {e}")
    AuthService = None

# Import email service
email_service = None
try:
    from services.email_service import email_service as imported_email_service
    email_service = imported_email_service
    print("✅ Email service loaded")
    print(f"✉️  Email service object: {email_service}")
    print(f"✉️  Email enabled: {email_service.email_enabled if email_service else 'N/A'}")
    print(f"✉️  SMTP Server: {email_service.smtp_server if email_service else 'N/A'}")
    print(f"✉️  SMTP Username: {email_service.smtp_username if email_service else 'N/A'}")
    if email_service and not email_service.email_enabled:
        print("⚠️  Email service loaded but EMAIL_ENABLED is not set to 'true'")
except Exception as e:
    print(f"⚠️ Email service error: {e}")
    import traceback
    traceback.print_exc()
    email_service = None

# Import auto-retrain service
auto_retrain_service = None
try:
    from services.auto_retrain_service import auto_retrain_service as imported_retrain_service
    auto_retrain_service = imported_retrain_service
    print("✅ Auto-retrain service loaded")
    print(f"🔄 Retrain threshold: {auto_retrain_service.retrain_threshold} files")
    print(f"📊 Current new files: {auto_retrain_service.new_files_count}")
except Exception as e:
    print(f"⚠️ Auto-retrain service error: {e}")
    auto_retrain_service = None

# -----------------------
# Paths and Model Setup
# -----------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "wildlife_model.h5")
CLASS_LABELS_PATH = os.path.join(BASE_DIR, "models", "class_labels.json")

# Initialize Keras model variable
model = None

def initialize_keras_model():
    """Initialize the Keras .h5 model"""
    global model, model_available
    
    if not os.path.exists(MODEL_PATH):
        print(f"⚠️ Keras model not found at {MODEL_PATH}")
        print(f"💡 Please train the model first using: python train_with_supabase.py")
        return False
    
    try:
        from tensorflow.keras.models import load_model
        model = load_model(MODEL_PATH)
        print(f"✅ Keras model loaded successfully from {MODEL_PATH}")
        return True
    except Exception as e:
        print(f"⚠️ Failed to initialize Keras model: {e}")
        model = None
        return False

def reload_model():
    """Reload the model (useful after retraining)"""
    global model, model_available, class_labels
    print("🔄 Reloading model...")
    
    # Reload model
    model_available = initialize_keras_model()
    
    # Reload class labels
    if os.path.exists(CLASS_LABELS_PATH):
        try:
            with open(CLASS_LABELS_PATH, 'r') as f:
                class_labels = json.load(f)
            print(f"✅ Reloaded {len(class_labels)} class labels: {class_labels}")
        except Exception as e:
            print(f"⚠️ Failed to reload class labels: {e}")
    
    return model_available

# Try to initialize the model
model_available = initialize_keras_model()

# -----------------------
# Load class labels
# -----------------------
import json

if os.path.exists(CLASS_LABELS_PATH):
    try:
        with open(CLASS_LABELS_PATH, 'r') as f:
            class_labels = json.load(f)
        print(f"✅ Loaded {len(class_labels)} class labels: {class_labels}")
    except Exception as e:
        print(f"⚠️ Failed to load class labels from JSON: {e}")
        class_labels = ["Unknown Species"]
else:
    print(f"⚠️ Class labels file not found at {CLASS_LABELS_PATH}")
    print(f"💡 Please train the model first using: python train_with_supabase.py")
    class_labels = ["Unknown Species"]

# -----------------------
# Utility: generate spectrogram
# -----------------------
def generate_spectrogram(audio_path):
    """Generate spectrogram from audio file"""
    try:
        y, sr = librosa.load(audio_path, sr=22050)
        S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512)
        S_DB = librosa.power_to_db(S, ref=np.max)

        plt.figure(figsize=(1.28, 1.28), dpi=100)  # Produces 128x128 image
        librosa.display.specshow(S_DB, sr=sr, cmap='gray_r')  # Grayscale colormap
        plt.axis('off')
        plt.tight_layout(pad=0)

        temp_image_path = f"temp_{uuid.uuid4().hex}.png"
        plt.savefig(temp_image_path, bbox_inches='tight', pad_inches=0)
        plt.close()

        img = Image.open(temp_image_path).convert("RGB")
        os.remove(temp_image_path)
        return img
    except Exception as e:
        print(f"Error generating spectrogram: {e}")
        return None

# -----------------------
# Authentication Endpoints
# -----------------------

@app.route('/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        required_fields = ['email', 'full_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"{field} is required"}), 400
        
        # Optional fields
        role = data.get('role', 'ranger')
        
        # Validate role
        valid_roles = ['admin', 'ranger', 'researcher', 'viewer']
        if role not in valid_roles:
            return jsonify({"error": f"Role must be one of: {', '.join(valid_roles)}"}), 400
        
        result, status_code = AuthService.register_user(
            email=data['email'],
            full_name=data['full_name'],
            role=role
        )
        
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Registration error: {str(e)}"}), 500

@app.route('/auth/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        email = data.get('email')
        
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        result, status_code = AuthService.login_user(email)
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Login error: {str(e)}"}), 500

@app.route('/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout current user"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        result, status_code = AuthService.logout_user()
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Logout error: {str(e)}"}), 500

@app.route('/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user information"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        result, status_code = AuthService.get_current_user()
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Error getting user info: {str(e)}"}), 500

@app.route('/auth/status', methods=['GET'])
@jwt_required(optional=True)
def check_auth_status():
    """Check current authentication status"""
    user_id = get_jwt_identity()
    if user_id:
        try:
            user_info = AuthService.get_current_user()
            if user_info[1] == 200:
                return jsonify({
                    "authenticated": True,
                    "user": user_info[0]['user']
                }), 200
            else:
                return jsonify({"authenticated": False, "error": "Invalid user"}), 401
        except Exception as e:
            return jsonify({"authenticated": False, "error": str(e)}), 500
    else:
        return jsonify({"authenticated": False, "message": "No token provided"}), 200

@app.route('/auth/validate', methods=['GET'])
@jwt_required()
def validate_token():
    """Validate current JWT token"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        result, status_code = AuthService.validate_token()
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Token validation error: {str(e)}"}), 500

# -----------------------
# Wildlife Detection Endpoints
# -----------------------

def create_wildlife_alert(detection_id, animal, location, risk_level, description, actions=None):
    """Create a wildlife alert in the database"""
    try:
        from services.database import db
        from datetime import datetime
        import uuid
        
        alert_uuid = str(uuid.uuid4())
        
        rows_inserted = db.execute_query(
            """INSERT INTO alerts (id, detection_id, animal, location, risk_level, status, description, actions)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (alert_uuid, detection_id, animal, location, risk_level, "Active", description, actions or [])
        )
        
        if rows_inserted > 0:
            return {
                "message": "Alert created successfully",
                "alert_id": alert_uuid
            }, 201
        else:
            return {"error": "Failed to create alert"}, 500
            
    except Exception as e:
        return {"error": f"Failed to create alert: {str(e)}"}, 500

@app.route('/alerts', methods=['GET'])
@jwt_required()
def get_alerts():
    """Get wildlife alerts for the current user"""
    try:
        # Get query parameters
        status = request.args.get('status', 'all')  # all, active, resolved, pending
        limit = min(int(request.args.get('limit', 20)), 100)  # Max 100 records
        offset = int(request.args.get('offset', 0))
        
        from services.database import db
        
        # Build query based on status filter
        base_query = """
            SELECT a.id, a.detection_id, a.animal, a.location, a.risk_level, a.status,
                   a.response_time, a.description, a.actions, a.created_at, a.resolved_at,
                   wd.user_id, wd.species, wd.confidence, wd.sensor_id
            FROM alerts a
            LEFT JOIN wildlife_detections wd ON a.detection_id = wd.id
        """
        
        params = []
        if status != 'all':
            base_query += " WHERE a.status = %s"
            params.append(status.title())  # Active, Resolved, Pending
        
        base_query += " ORDER BY a.created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, offset])
        
        alerts = db.execute_query(base_query, params, fetch=True)
        
        # Convert datetime and UUID objects to strings safely
        for alert in alerts:
            alert['id'] = str(alert['id'])
            alert['detection_id'] = str(alert['detection_id']) if alert['detection_id'] else None
            alert['created_at'] = safe_isoformat(alert['created_at'])
            alert['resolved_at'] = safe_isoformat(alert['resolved_at'])
            alert['actions'] = safe_json_parse(alert.get('actions', []))
            if alert['user_id']:
                alert['user_id'] = str(alert['user_id'])
        
        return jsonify({
            "alerts": alerts,
            "count": len(alerts)
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to get alerts: {str(e)}"}), 500

@app.route('/alerts/<alert_id>', methods=['PUT'])
@jwt_required()
def update_alert_status(alert_id):
    """Update alert status (resolve, reopen, etc.)"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        status = data.get('status')
        response_time = data.get('response_time')
        actions = data.get('actions', [])
        
        if not status:
            return jsonify({"error": "Status is required"}), 400
        
        # Validate status
        valid_statuses = ['Active', 'Resolved', 'Pending']
        if status not in valid_statuses:
            return jsonify({"error": f"Status must be one of: {', '.join(valid_statuses)}"}), 400
        
        from services.database import db
        from datetime import datetime
        
        # Prepare update query
        update_fields = ["status = %s", "updated_at = %s"]
        params = [status, datetime.now()]
        
        if response_time:
            update_fields.append("response_time = %s")
            params.append(response_time)
        
        if actions:
            update_fields.append("actions = %s")
            params.append(actions)
        
        if status == 'Resolved':
            update_fields.append("resolved_at = %s")
            params.append(datetime.now())
        
        params.append(alert_id)
        
        rows_updated = db.execute_query(
            f"UPDATE alerts SET {', '.join(update_fields)} WHERE id = %s",
            params
        )
        
        if rows_updated > 0:
            return jsonify({"message": "Alert updated successfully"}), 200
        else:
            return jsonify({"error": "Alert not found"}), 404
            
    except Exception as e:
        return jsonify({"error": f"Failed to update alert: {str(e)}"}), 500

@app.route('/alerts/stats', methods=['GET'])
@jwt_required()
def get_alert_stats():
    """Get alert statistics for dashboard"""
    try:
        from services.database import db
        
        # Get various alert statistics
        stats = {
            "total_alerts": 0,
            "active_alerts": 0,
            "resolved_alerts": 0,
            "critical_alerts": 0,
            "alerts_today": 0,
            "avg_response_time": "N/A"
        }
        
        # Total alerts
        total_result = db.execute_query(
            "SELECT COUNT(*) as count FROM alerts",
            fetch='one'
        )
        stats["total_alerts"] = total_result['count'] if total_result else 0
        
        # Active alerts
        active_result = db.execute_query(
            "SELECT COUNT(*) as count FROM alerts WHERE status = 'Active'",
            fetch='one'
        )
        stats["active_alerts"] = active_result['count'] if active_result else 0
        
        # Resolved alerts
        resolved_result = db.execute_query(
            "SELECT COUNT(*) as count FROM alerts WHERE status = 'Resolved'",
            fetch='one'
        )
        stats["resolved_alerts"] = resolved_result['count'] if resolved_result else 0
        
        # Critical alerts
        critical_result = db.execute_query(
            "SELECT COUNT(*) as count FROM alerts WHERE risk_level = 'Critical'",
            fetch='one'
        )
        stats["critical_alerts"] = critical_result['count'] if critical_result else 0
        
        # Alerts today
        today_result = db.execute_query(
            "SELECT COUNT(*) as count FROM alerts WHERE DATE(created_at) = CURRENT_DATE",
            fetch='one'
        )
        stats["alerts_today"] = today_result['count'] if today_result else 0
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to get alert stats: {str(e)}"}), 500

@app.route('/detections', methods=['POST'])
@jwt_required()
def save_detection():
    """Save a wildlife detection result"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Required fields
        species = data.get('species')
        behavior = data.get('behavior')
        confidence = data.get('confidence')
        location = data.get('location')
        
        if not all([species, behavior, confidence is not None, location]):
            return jsonify({"error": "Species, behavior, confidence, and location are required"}), 400
        
        # Optional fields with defaults
        coordinates = data.get('coordinates', {})
        risk_level = data.get('risk_level', 'Medium')
        sensor_id = data.get('sensor_id', 'WEB-CLIENT')
        audio_signature = data.get('audio_signature')
        
        result, status_code = AuthService.save_wildlife_detection(
            species=species,
            behavior=behavior,
            confidence=confidence,
            location=location,
            coordinates=coordinates,
            risk_level=risk_level,
            sensor_id=sensor_id,
            audio_signature=audio_signature
        )
        
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Failed to save detection: {str(e)}"}), 500

@app.route('/detections', methods=['GET'])
@jwt_required()
def get_detections():
    """Get wildlife detections"""
    try:
        # Get query parameters
        limit = min(int(request.args.get('limit', 20)), 100)  # Max 100 records
        offset = int(request.args.get('offset', 0))
        
        from services.database import db
        detections = db.execute_query(
            """SELECT id, species, behavior, confidence, location, coordinates,
                      risk_level, sensor_id, audio_signature, timestamp, status, created_at
               FROM wildlife_detections 
               ORDER BY created_at DESC 
               LIMIT %s OFFSET %s""",
            (limit, offset),
            fetch=True
        )
        
        # Convert datetime and UUID objects to strings safely
        for detection in detections:
            detection['id'] = str(detection['id'])
            detection['timestamp'] = safe_isoformat(detection['timestamp'])
            detection['created_at'] = safe_isoformat(detection['created_at'])
        
        return jsonify({
            "detections": detections,
            "count": len(detections)
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to get detections: {str(e)}"}), 500

# -----------------------
# Enhanced Predict Endpoint (with auth)
# -----------------------
@app.route('/predict', methods=['POST'])
@jwt_required(optional=True)  # Optional auth for backward compatibility
def predict_audio_emotion():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Check if model is available
    if not model_available or model is None:
        return jsonify({
            "error": "ML model not available",
            "predicted_class": "Model Unavailable",
            "confidence_scores": [0.0],
            "saved_to_profile": False,
            "message": "Keras model is not loaded. Please train the model first using: python train_with_supabase.py"
        }), 503

    # Save audio temporarily
    temp_audio_path = f"temp_{uuid.uuid4().hex}.wav"
    file.save(temp_audio_path)

    try:
        # Generate spectrogram
        img = generate_spectrogram(temp_audio_path)
        if img is None:
            raise Exception("Failed to generate spectrogram")
            
        img = img.resize((128, 128))
        img_array = np.array(img).astype(np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Predict with Keras model
        predictions = model.predict(img_array, verbose=0)

        predicted_index = np.argmax(predictions[0])
        predicted_class = class_labels[predicted_index] if predicted_index < len(class_labels) else "Unknown"
        confidence_scores = predictions.tolist()
        
        # Save audio to Supabase in the predicted class folder
        audio_uploaded = False
        try:
            from services.supabase_storage import storage_manager
            # Upload to audios bucket under predicted class folder
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            remote_path = f"{predicted_class}/{timestamp}_{file.filename}"
            audio_uploaded = storage_manager.upload_file(
                storage_manager.SOUNDS_BUCKET,
                temp_audio_path,
                remote_path
            )
            if audio_uploaded:
                print(f"✅ Audio saved to Supabase: {remote_path}")
                
                # Increment auto-retrain counter
                if auto_retrain_service:
                    auto_retrain_service.increment_new_files()
            else:
                print(f"⚠️ Failed to upload audio to Supabase")
        except Exception as upload_error:
            print(f"⚠️ Error uploading audio to Supabase: {upload_error}")
        
        # If user is authenticated, save the detection and create alert
        user_id = get_jwt_identity()
        detection_saved = False
        alert_created = False
        email_sent = False
        
        print(f"[DEBUG] User ID from JWT: {user_id}")  # Debug log
        print(f"[DEBUG] AuthService available: {AuthService is not None}")  # Debug log
        print(f"[DEBUG] Email service available: {email_service is not None}")  # Debug log
        
        if user_id and AuthService:
            try:
                print(f"[DEBUG] Attempting to save detection for user: {user_id}")  # Debug log
                # Create a more detailed detection record
                detection_result = AuthService.save_wildlife_detection(
                    species=predicted_class,
                    behavior="Audio Classification",
                    confidence=float(predictions[0][predicted_index]) * 100,
                    location="Audio Upload",
                    coordinates={"source": "file_upload"},
                    risk_level="Medium",
                    sensor_id="AUDIO-UPLOAD",
                    audio_signature=f"{file.filename} - {predicted_class}"
                )
                detection_saved = detection_result[1] == 201
                detection_id = detection_result[0].get('detection_id') if detection_saved else None
                
                print(f"[DEBUG] Detection saved: {detection_saved}, ID: {detection_id}")  # Debug log
                
                # Create alert for this detection
                if detection_saved and detection_id:
                    print(f"[DEBUG] Creating alert for detection: {detection_id}")  # Debug log
                    alert_result = create_wildlife_alert(
                        detection_id=detection_id,
                        animal=predicted_class,
                        location="Audio Upload",
                        risk_level="Medium",
                        description=f"AI detected {predicted_class} from uploaded audio file: {file.filename}"
                    )
                    alert_created = alert_result[1] == 201
                    print(f"[DEBUG] Alert created: {alert_created}")  # Debug log
                    
                    # Send email notification to the user
                    if alert_created and email_service:
                        print(f"[DEBUG] Attempting to send email notification")  # Debug log
                        user_info = AuthService.get_current_user()
                        if user_info[1] == 200:
                            user_data = user_info[0]['user']
                            detection_data = {
                                'species': predicted_class,
                                'behavior': 'Audio Classification',
                                'confidence': float(predictions[0][predicted_index]) * 100,
                                'location': 'Audio Upload',
                                'risk_level': 'Medium',
                                'sensor_id': 'AUDIO-UPLOAD',
                                'timestamp': datetime.now()
                            }
                            email_sent = email_service.send_wildlife_alert_email(
                                to_email=user_data['email'],
                                user_name=user_data['full_name'],
                                detection_data=detection_data
                            )
                            print(f"[DEBUG] Email sent: {email_sent}")  # Debug log
                        else:
                            print(f"[DEBUG] Failed to get user info: {user_info}")  # Debug log
                            
            except Exception as db_error:
                print(f"Warning: Failed to save detection/alert to database: {db_error}")
                detection_saved = False
                alert_created = False
        else:
            print(f"[DEBUG] Skipping alert/email - User not authenticated or AuthService unavailable")  # Debug log

        # Get retraining status if available
        retrain_status = None
        if auto_retrain_service:
            retrain_status = {
                "audio_saved_to_supabase": audio_uploaded,
                "new_files_count": auto_retrain_service.new_files_count,
                "retrain_threshold": auto_retrain_service.retrain_threshold,
                "retraining_triggered": auto_retrain_service.is_running
            }
        
        return jsonify({
            "predicted_class": predicted_class,
            "confidence_scores": confidence_scores,
            "saved_to_profile": detection_saved,
            "alert_created": alert_created,
            "email_sent": email_sent,
            "retrain_status": retrain_status
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

# -----------------------
# Metadata Endpoint
# -----------------------
@app.route('/metadata', methods=['POST'])
def get_audio_metadata():
    """Get audio metadata"""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    # Save audio temporarily
    temp_audio_path = f"temp_{uuid.uuid4().hex}.wav"
    file.save(temp_audio_path)

    try:
        # Extract audio metadata
        y, sr = librosa.load(temp_audio_path, sr=None, mono=False)  # preserve original channels
        duration = librosa.get_duration(y=y, sr=sr)
        channels = 1 if y.ndim == 1 else y.shape[0]
        file_size = os.path.getsize(temp_audio_path)

        return jsonify({
            "filename": file.filename,
            "sample_rate": int(sr),
            "duration_seconds": float(duration),
            "channels": int(channels),
            "file_size_bytes": file_size
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

# -----------------------
# Health Check & Info Endpoints
# -----------------------

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        db_status = "connected"
        try:
            from services.database import db
            db.execute_query("SELECT 1", fetch='one')
        except Exception as e:
            db_status = f"error: {str(e)}"
        
        return jsonify({
            "status": "healthy",
            "database": db_status,
            "model_loaded": model_available,
            "class_labels": class_labels,
            "timestamp": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

@app.route('/info', methods=['GET'])
def get_info():
    """Get API information"""
    return jsonify({
        "name": "Wildlife Monitoring API",
        "version": "1.0.0",
        "description": "API for wildlife audio classification and monitoring",
        "model_status": "loaded" if model_available else "unavailable",
        "tensorflow_version": tf.__version__,
        "endpoints": {
            "auth": {
                "POST /auth/register": "Register new user",
                "POST /auth/login": "Login user",
                "POST /auth/logout": "Logout user (requires auth)",
                "GET /auth/me": "Get current user info (requires auth)",
                "GET /auth/validate": "Validate token (requires auth)"
            },
            "predictions": {
                "POST /predict": "Classify wildlife audio",
                "POST /metadata": "Get audio metadata"
            },
            "detections": {
                "POST /detections": "Save detection (requires auth)",
                "GET /detections": "Get user detections (requires auth)"
            },
            "system": {
                "GET /health": "Health check",
                "GET /info": "API information",
                "GET /retrain/status": "Get retraining status",
                "POST /retrain/trigger": "Manually trigger retraining (requires auth)"
            }
        }
    }), 200

@app.route('/retrain/status', methods=['GET'])
def get_retrain_status():
    """Get automatic retraining status"""
    try:
        if not auto_retrain_service:
            return jsonify({"error": "Auto-retrain service not available"}), 503
        
        status = auto_retrain_service.get_status()
        
        # Add model file information
        if os.path.exists(MODEL_PATH):
            import time
            mod_time = os.path.getmtime(MODEL_PATH)
            status['model_last_modified'] = datetime.fromtimestamp(mod_time).isoformat()
            status['model_age_hours'] = (datetime.now() - datetime.fromtimestamp(mod_time)).total_seconds() / 3600
        
        if os.path.exists(CLASS_LABELS_PATH):
            with open(CLASS_LABELS_PATH, 'r') as f:
                labels = json.load(f)
            status['current_classes'] = labels
            status['num_classes'] = len(labels)
        
        return jsonify(status), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/retrain/trigger', methods=['POST'])
@jwt_required()
def trigger_retrain():
    """Manually trigger model retraining"""
    try:
        if not auto_retrain_service:
            return jsonify({"error": "Auto-retrain service not available"}), 503
        
        if auto_retrain_service.is_running:
            return jsonify({
                "message": "Retraining already in progress",
                "status": auto_retrain_service.get_status()
            }), 409
        
        # Trigger retraining
        auto_retrain_service.trigger_retrain_async()
        
        return jsonify({
            "message": "Retraining started in background",
            "status": auto_retrain_service.get_status()
        }), 202
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -----------------------
# Error Handlers
# -----------------------

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

# JWT Error Handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({"error": "Token has expired"}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({"error": "Invalid token"}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({"error": "Authorization token is required"}), 401

# -----------------------
# Run App
# -----------------------
if __name__ == '__main__':
    print(f"🚀 Starting Wildlife Monitoring API...")
    print(f"📊 Model Status: {'✅ Loaded' if model_available else '❌ Not Available'}")
    print(f"🔊 Class Labels: {len(class_labels)} species")
    print(f"🔐 Auth Service: {'✅ Available' if AuthService else '❌ Not Available'}")
    app.run(debug=True, host='0.0.0.0', port=5000)