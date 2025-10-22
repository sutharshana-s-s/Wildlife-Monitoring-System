from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from email_validator import validate_email, EmailNotValidError
from services.database import db
import uuid
from datetime import datetime, timedelta

class AuthService:
    @staticmethod
    def register_user(email, full_name, role='ranger', department=None, phone=None):
        """Register a new user (email-only authentication for Supabase compatibility)"""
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
            
            # For Supabase-style auth, we don't store passwords locally
            # The password handling is done by Supabase Auth
            
            # Generate UUID for the user
            user_uuid = str(uuid.uuid4())
            
            # Insert new user
            user_id = db.execute_query(
                """INSERT INTO users (id, email, full_name, role, department, phone) 
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (user_uuid, email, full_name, role, department, phone)
            )
            
            if user_id is not None:
                return {
                    "message": "User registered successfully",
                    "user_id": user_uuid
                }, 201
            else:
                return {"error": "Failed to create user"}, 500
                
        except Exception as e:
            return {"error": f"Registration failed: {str(e)}"}, 500
    
    @staticmethod
    def login_user(email):
        """Authenticate user with email-only (Supabase-style authentication)"""
        try:
            # Get user from database (handle missing columns gracefully)
            user = db.execute_query(
                """SELECT id, email, full_name, role, 
                          COALESCE(department, '') as department,
                          COALESCE(is_active, true) as is_active 
                   FROM users WHERE email = %s""",
                (email,),
                fetch='one'
            )
            
            # If user doesn't exist, auto-register them (Supabase-style)
            if not user:
                print(f"🔄 Auto-registering new user: {email}")
                
                # Extract name from email (simple approach)
                name_part = email.split('@')[0]
                full_name = name_part.replace('.', ' ').replace('_', ' ').title()
                
                # Auto-register with default role 'ranger'
                register_result, status_code = AuthService.register_user(
                    email=email,
                    full_name=full_name,
                    role='ranger'  # Default role for auto-registered users
                )
                
                if status_code != 201:
                    return register_result, status_code
                
                # Now get the newly created user
                user = db.execute_query(
                    """SELECT id, email, full_name, role, 
                              COALESCE(department, '') as department,
                              COALESCE(is_active, true) as is_active 
                       FROM users WHERE email = %s""",
                    (email,),
                    fetch='one'
                )
                
                if not user:
                    return {"error": "Failed to create user account"}, 500
            
            if not user['is_active']:
                return {"error": "Account is deactivated"}, 401
            
            # Create JWT token (no password verification for Supabase-style auth)
            additional_claims = {
                "role": user['role'],
                "department": user.get('department', ''),
                "full_name": user['full_name']
            }
            
            access_token = create_access_token(
                identity=user['id'],
                additional_claims=additional_claims,
                expires_delta=timedelta(hours=24)
            )
            
            # Store session in database
            from flask_jwt_extended import decode_token
            decoded_token = decode_token(access_token)
            jti = decoded_token['jti']
            expires_at = datetime.fromtimestamp(decoded_token['exp'])
            
            db.execute_query(
                "INSERT INTO user_sessions (user_id, token_jti, expires_at) VALUES (%s, %s, %s)",
                (user['id'], jti, expires_at)
            )
            
            return {
                "message": "Login successful",
                "access_token": access_token,
                "user": {
                    "id": user['id'],
                    "email": user['email'],
                    "full_name": user['full_name'],
                    "role": user['role'],
                    "department": user.get('department', '')
                }
            }, 200
            
        except Exception as e:
            return {"error": f"Login failed: {str(e)}"}, 500
    
    @staticmethod
    def logout_user():
        """Logout user by invalidating JWT token"""
        try:
            jti = get_jwt()['jti']
            
            # Remove session from database
            db.execute_query(
                "DELETE FROM user_sessions WHERE token_jti = %s",
                (jti,)
            )
            
            return {"message": "Logout successful"}, 200
            
        except Exception as e:
            return {"error": f"Logout failed: {str(e)}"}, 500
    
    @staticmethod
    def logout_user():
        """Logout user by invalidating JWT token"""
        try:
            jti = get_jwt()['jti']
            
            # Remove session from database
            db.execute_query(
                "DELETE FROM user_sessions WHERE token_jti = %s",
                (jti,)
            )
            
            return {"message": "Logout successful"}, 200
            
        except Exception as e:
            return {"error": f"Logout failed: {str(e)}"}, 500
    
    @staticmethod
    def get_current_user():
        """Get current authenticated user info"""
        try:
            user_id = get_jwt_identity()
            
            user = db.execute_query(
                """SELECT id, email, full_name, role, 
                          COALESCE(department, '') as department,
                          COALESCE(phone, '') as phone,
                          created_at 
                   FROM users WHERE id = %s AND COALESCE(is_active, true) = true""",
                (user_id,),
                fetch='one'
            )
            
            if not user:
                return {"error": "User not found"}, 404
            
            return {
                "user": {
                    "id": user['id'],
                    "email": user['email'],
                    "full_name": user['full_name'],
                    "role": user['role'],
                    "department": user.get('department', ''),
                    "phone": user.get('phone', ''),
                    "created_at": user['created_at'].isoformat() if user['created_at'] else None
                }
            }, 200
            
        except Exception as e:
            return {"error": f"Failed to get user info: {str(e)}"}, 500
    
    @staticmethod
    def validate_token():
        """Check if current token is valid"""
        try:
            jti = get_jwt()['jti']
            
            # Check if session exists in database
            session = db.execute_query(
                "SELECT expires_at FROM user_sessions WHERE token_jti = %s",
                (jti,),
                fetch='one'
            )
            
            if not session:
                return {"error": "Invalid session"}, 401
            
            if session['expires_at'] < datetime.now():
                # Clean up expired session
                db.execute_query(
                    "DELETE FROM user_sessions WHERE token_jti = %s",
                    (jti,)
                )
                return {"error": "Session expired"}, 401
            
            return {"message": "Token is valid"}, 200
            
        except Exception as e:
            return {"error": f"Token validation failed: {str(e)}"}, 500
    
    @staticmethod
    def validate_token():
        """Check if current token is valid"""
        try:
            jti = get_jwt()['jti']
            
            # Check if session exists in database
            session = db.execute_query(
                "SELECT expires_at FROM user_sessions WHERE token_jti = %s",
                (jti,),
                fetch='one'
            )
            
            if not session:
                return {"error": "Invalid session"}, 401
            
            if session['expires_at'] < datetime.now():
                # Clean up expired session
                db.execute_query(
                    "DELETE FROM user_sessions WHERE token_jti = %s",
                    (jti,)
                )
                return {"error": "Session expired"}, 401
            
            return {"message": "Token is valid"}, 200
            
        except Exception as e:
            return {"error": f"Token validation failed: {str(e)}"}, 500
    
    @staticmethod
    def save_wildlife_detection(species, behavior, confidence, location, coordinates=None, 
                               risk_level='Medium', sensor_id='WEB-CLIENT', audio_signature=None):
        """Save a wildlife detection to the database"""
        try:
            user_id = get_jwt_identity()
            
            if not user_id:
                return {"error": "Authentication required"}, 401
            
            # Generate UUID for the detection
            detection_uuid = str(uuid.uuid4())
            
            # Insert detection into database
            rows_inserted = db.execute_query(
                """INSERT INTO wildlife_detections 
                   (id, user_id, species, behavior, confidence, location, coordinates, 
                    risk_level, sensor_id, audio_signature, timestamp) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (detection_uuid, user_id, species, behavior, confidence, location, 
                 coordinates if coordinates else {}, risk_level, sensor_id, 
                 audio_signature, datetime.now())
            )
            
            if rows_inserted > 0:
                return {
                    "message": "Wildlife detection saved successfully",
                    "detection_id": detection_uuid
                }, 201
            else:
                return {"error": "Failed to save detection"}, 500
                
        except Exception as e:
            return {"error": f"Failed to save detection: {str(e)}"}, 500