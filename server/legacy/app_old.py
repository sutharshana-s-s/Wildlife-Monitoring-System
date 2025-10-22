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
# Try different TensorFlow Lite import methods
try:
    # TensorFlow 2.x method
    interpreter_class = tf.lite.Interpreter
except AttributeError:
    try:
        # Alternative import method
        from tensorflow import lite
        interpreter_class = lite.Interpreter
    except (ImportError, AttributeError):
        try:
            # Fallback for older versions
            import tensorflow.lite as tflite
            interpreter_class = tflite.Interpreter
        except ImportError:
            print("⚠️ TensorFlow Lite not available. Prediction will be disabled.")
            interpreter_class = None
import uuid
from dotenv import load_dotenv
from datetime import datetime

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
    from database import db
    db.create_tables()
    print("✅ Database initialized successfully")
except Exception as e:
    print(f"⚠️ Database initialization error: {e}")
    print("⚠️ Continuing without database...")

# Import auth service
try:
    from auth_simple import AuthService
    print("✅ Simplified authentication service loaded")
except Exception as e:
    print(f"⚠️ Auth service error: {e}")
    AuthService = None

# -----------------------
# Paths
# -----------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/
MODEL_PATH = os.path.join(BASE_DIR,  "cnn_model_final_quant.tflite")
CLASSIFY_OUTPUT_DIR = os.path.join(BASE_DIR,"cnn_dataset_balanced", "split", "train")

# -----------------------
# Load TFLite model
# -----------------------
if not os.path.exists(MODEL_PATH):
    print(f"⚠️ TFLite model not found at {MODEL_PATH}.")
    print("⚠️ Prediction functionality will be disabled.")
    interpreter = None
    class_labels = ["Unknown Species"]
elif interpreter_class is None:
    print("⚠️ TensorFlow Lite not available. Prediction will be disabled.")
    interpreter = None
    class_labels = ["Unknown Species"]
else:
    try:
        interpreter = interpreter_class(model_path=MODEL_PATH)
        interpreter.allocate_tensors()
        input_details = interpreter.get_input_details()
        output_details = interpreter.get_output_details()
        print("✅ TensorFlow Lite model loaded successfully")
    except Exception as e:
        print(f"⚠️ Failed to load TFLite model: {e}")
        interpreter = None
        class_labels = ["Unknown Species"]

# -----------------------
# Load class labels
# -----------------------
if os.path.exists(CLASSIFY_OUTPUT_DIR):
    try:
        class_labels = sorted(os.listdir(CLASSIFY_OUTPUT_DIR))
        print(f"✅ Loaded {len(class_labels)} class labels: {class_labels}")
    except Exception as e:
        print(f"⚠️ Failed to load class labels: {e}")
        class_labels = ["Unknown Species"]
else:
    print(f"⚠️ Classify output directory not found at {CLASSIFY_OUTPUT_DIR}")
    class_labels = ["Unknown Species"]

# -----------------------
# Utility: generate spectrogram (same as retrain script)
# -----------------------
def generate_spectrogram(audio_path):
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

# -----------------------
# Authentication Endpoints
# -----------------------

@app.route('/auth/register', methods=['POST'])
def register():
    """Register a new user (simplified)"""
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
        
        result, status_code = AuthService.create_user(
            email=data['email'],
            full_name=data['full_name'],
            role=role
        )
        
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Registration error: {str(e)}"}), 500

@app.route('/auth/login', methods=['POST'])
def login():
    """Authenticate user (simplified - no password)"""
    if not AuthService:
        return jsonify({"error": "Authentication service not available"}), 503
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        email = data.get('email')
        role = data.get('role')  # Optional for auto-creation
        
        if not email:
            return jsonify({"error": "Email is required"}), 400
        
        result, status_code = AuthService.login_user(email, role)
        return jsonify(result), status_code
        
    except Exception as e:
        return jsonify({"error": f"Login error: {str(e)}"}), 500

@app.route('/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout current user (simplified)"""
    try:
        return jsonify({"message": "Logout successful"}), 200
        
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

@app.route('/auth/validate', methods=['GET'])
@jwt_required()
def validate_token():
    """Validate current JWT token"""
    try:
        return jsonify({"message": "Token is valid"}), 200
        
    except Exception as e:
        return jsonify({"error": f"Token validation error: {str(e)}"}), 500

# -----------------------
# Wildlife Detection Endpoints
# -----------------------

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
        behavior = data.get('behavior', 'Unknown')
        confidence = data.get('confidence')
        location = data.get('location', 'Unknown')
        
        if not species or confidence is None:
            return jsonify({"error": "Species and confidence are required"}), 400
        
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
        
        from database import db
        detections = db.execute_query(
            """SELECT id, species, behavior, confidence, location, coordinates,
                      risk_level, sensor_id, audio_signature, timestamp, status, created_at
               FROM wildlife_detections 
               ORDER BY created_at DESC 
               LIMIT %s OFFSET %s""",
            (limit, offset),
            fetch=True
        )
        
        # Convert datetime and UUID objects to strings
        for detection in detections:
            detection['id'] = str(detection['id'])
            if detection['timestamp']:
                detection['timestamp'] = detection['timestamp'].isoformat()
            if detection['created_at']:
                detection['created_at'] = detection['created_at'].isoformat()
        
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
    if interpreter is None:
        return jsonify({
            "error": "ML model not available",
            "predicted_class": "Model Unavailable",
            "confidence_scores": [0.0],
            "saved_to_profile": False,
            "message": "TensorFlow Lite model is not loaded. Please check server configuration."
        }), 503

    # Save audio temporarily
    temp_audio_path = f"temp_{uuid.uuid4().hex}.wav"
    file.save(temp_audio_path)

    try:
        # Generate spectrogram
        img = generate_spectrogram(temp_audio_path)
        img = img.resize((128, 128))
        img_array = np.array(img).astype(np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Predict with TFLite
        interpreter.set_tensor(input_details[0]['index'], img_array)
        interpreter.invoke()
        predictions = interpreter.get_tensor(output_details[0]['index'])

        predicted_index = np.argmax(predictions)
        predicted_class = class_labels[predicted_index] if predicted_index < len(class_labels) else "Unknown"
        confidence_scores = predictions.tolist()
        
        # If user is authenticated, save the detection
        user_id = get_jwt_identity()
        detection_saved = False
        if user_id:
            try:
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
            except Exception as db_error:
                print(f"Warning: Failed to save detection to database: {db_error}")
                detection_saved = False
        else:
            detection_saved = False

        return jsonify({
            "predicted_class": predicted_class,
            "confidence_scores": confidence_scores,
            "saved_to_profile": detection_saved
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)

# -----------------------
# Endpoint: Metadata
# -----------------------
@app.route('/metadata', methods=['POST'])
def get_audio_metadata():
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
            "sample_rate": sr,
            "duration_seconds": duration,
            "channels": channels,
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
            from database import db
            db.execute_query("SELECT 1", fetch='one')
        except Exception as e:
            db_status = f"error: {str(e)}"
        
        return jsonify({
            "status": "healthy",
            "database": db_status,
            "model_loaded": os.path.exists(MODEL_PATH),
            "class_labels": class_labels if 'class_labels' in globals() else [],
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
                "GET /info": "API information"
            }
        }
    }), 200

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
    app.run(debug=True)
