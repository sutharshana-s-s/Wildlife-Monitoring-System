from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from email_validator import validate_email, EmailNotValidError
from services.database import db
import uuid
from datetime import datetime, timedelta

class AuthService:
    @staticmethod
    def create_user(email, full_name, role='ranger'):
        """Create a new user (simplified - no password since not in schema)"""
        try:
            # Validate email
            try:
                valid = validate_email(email)
                email = valid.email
            except EmailNotValidError:
                return {"error": "Invalid email format"}, 400
            
            # Check if user already exists
            existing_user = db.execute_query(
                "SELECT id FROM users WHERE email = %s",
                (email,),
                fetch='one'
            )
            
            if existing_user:
                return {"error": "User with this email already exists"}, 409
            
            # Insert new user
            user = db.execute_query(
                """INSERT INTO users (email, full_name, role) 
                   VALUES (%s, %s, %s) RETURNING id, email, full_name, role""",
                (email, full_name, role),
                fetch='one'
            )
            
            if user:
                return {
                    "message": "User created successfully",
                    "user": {
                        "id": str(user['id']),
                        "email": user['email'],
                        "full_name": user['full_name'],
                        "role": user['role']
                    }
                }, 201
            else:
                return {"error": "Failed to create user"}, 500
                
        except Exception as e:
            return {"error": f"User creation failed: {str(e)}"}, 500
    
    @staticmethod
    def login_user(email, role=None):
        """Simple login (no password verification since not in schema)"""
        try:
            # Get user from database
            user = db.execute_query(
                """SELECT id, email, full_name, role 
                   FROM users WHERE email = %s""",
                (email,),
                fetch='one'
            )
            
            if not user:
                # For demo purposes, create user if they don't exist
                if role:
                    return AuthService.create_user(email, email.split('@')[0].title(), role)
                else:
                    return {"error": "User not found. Please register first."}, 404
            
            # Create JWT token
            additional_claims = {
                "role": user['role'],
                "full_name": user['full_name']
            }
            
            access_token = create_access_token(
                identity=str(user['id']),
                additional_claims=additional_claims,
                expires_delta=timedelta(hours=24)
            )
            
            return {
                "message": "Login successful",
                "access_token": access_token,
                "user": {
                    "id": str(user['id']),
                    "email": user['email'],
                    "full_name": user['full_name'],
                    "role": user['role']
                }
            }, 200
            
        except Exception as e:
            return {"error": f"Login failed: {str(e)}"}, 500
    
    @staticmethod
    def get_current_user():
        """Get current authenticated user info"""
        try:
            user_id = get_jwt_identity()
            
            user = db.execute_query(
                """SELECT id, email, full_name, role, created_at 
                   FROM users WHERE id = %s""",
                (user_id,),
                fetch='one'
            )
            
            if not user:
                return {"error": "User not found"}, 404
            
            return {
                "user": {
                    "id": str(user['id']),
                    "email": user['email'],
                    "full_name": user['full_name'],
                    "role": user['role'],
                    "created_at": user['created_at'].isoformat() if user['created_at'] else None
                }
            }, 200
            
        except Exception as e:
            return {"error": f"Failed to get user info: {str(e)}"}, 500
    
    @staticmethod
    def save_wildlife_detection(species, behavior, confidence, location, coordinates, 
                              risk_level, sensor_id, audio_signature=None):
        """Save a wildlife detection to the database"""
        try:
            detection = db.execute_query(
                """INSERT INTO wildlife_detections 
                   (species, behavior, confidence, location, coordinates, risk_level, 
                    sensor_id, audio_signature)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
                   RETURNING id""",
                (species, behavior, confidence, location, coordinates, 
                 risk_level, sensor_id, audio_signature),
                fetch='one'
            )
            
            return {
                "message": "Detection saved successfully",
                "detection_id": str(detection['id'])
            }, 201
            
        except Exception as e:
            return {"error": f"Failed to save detection: {str(e)}"}, 500
    
    @staticmethod
    def save_audio_classification(audio_file_id, species, confidence, behavior, 
                                emotion, location, audio_features):
        """Save audio classification result"""
        try:
            classification = db.execute_query(
                """INSERT INTO audio_classifications 
                   (audio_file_id, species, confidence, behavior, emotion, location, 
                    audio_features, status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, 'completed') 
                   RETURNING id""",
                (audio_file_id, species, confidence, behavior, emotion, location, audio_features),
                fetch='one'
            )
            
            return {
                "message": "Classification saved successfully",
                "classification_id": str(classification['id'])
            }, 201
            
        except Exception as e:
            return {"error": f"Failed to save classification: {str(e)}"}, 500
    
    @staticmethod
    def save_audio_file(filename, file_path, file_size, mime_type, uploaded_by, 
                       location=None, coordinates=None):
        """Save audio file metadata"""
        try:
            audio_file = db.execute_query(
                """INSERT INTO audio_files 
                   (filename, file_path, file_size, mime_type, uploaded_by, location, coordinates)
                   VALUES (%s, %s, %s, %s, %s, %s, %s) 
                   RETURNING id""",
                (filename, file_path, file_size, mime_type, uploaded_by, location, coordinates),
                fetch='one'
            )
            
            return {
                "message": "Audio file saved successfully",
                "audio_file_id": str(audio_file['id'])
            }, 201
            
        except Exception as e:
            return {"error": f"Failed to save audio file: {str(e)}"}, 500