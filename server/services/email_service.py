import os
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from datetime import datetime
from dotenv import load_dotenv
import logging

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        # Email configuration from environment variables
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.from_email = os.getenv('FROM_EMAIL', self.smtp_username)
        self.from_name = os.getenv('FROM_NAME', 'Wildlife Monitoring System')
        
        # Enable/disable email sending
        email_enabled_str = os.getenv('EMAIL_ENABLED', 'false').lower().strip()
        self.email_enabled = email_enabled_str in ['true', '1', 'yes', 'on']
        
        logger.info(f"Email configuration: EMAIL_ENABLED={os.getenv('EMAIL_ENABLED')} -> {self.email_enabled}")
        logger.info(f"SMTP Server: {self.smtp_server}:{self.smtp_port}")
        logger.info(f"SMTP Username: {self.smtp_username}")
        
        if not self.email_enabled:
            logger.warning("Email service is disabled. Set EMAIL_ENABLED=true to enable email notifications.")
        elif not all([self.smtp_username, self.smtp_password]):
            logger.warning("Email configuration incomplete. Please set SMTP_USERNAME and SMTP_PASSWORD environment variables.")
            self.email_enabled = False
        else:
            logger.info("✅ Email service is enabled and configured")
    
    def send_wildlife_alert_email(self, to_email, user_name, detection_data):
        """Send wildlife detection alert email to user"""
        try:
            if not self.email_enabled:
                logger.info(f"Email sending disabled. Would send alert to {to_email}")
                return True
            
            # Create the email content
            subject = f"🚨 Wildlife Alert: {detection_data['species']} Detected"
            
            # HTML email template
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                    .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                    .header {{ background: linear-gradient(135deg, #2d5a27 0%, #4a7c59 100%); color: white; padding: 30px 20px; text-align: center; }}
                    .header h1 {{ margin: 0; font-size: 24px; }}
                    .content {{ padding: 30px 20px; }}
                    .alert-box {{ background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 20px; margin: 20px 0; }}
                    .risk-level {{ display: inline-block; padding: 6px 12px; border-radius: 6px; color: white; font-weight: bold; }}
                    .risk-critical {{ background-color: #dc3545; }}
                    .risk-high {{ background-color: #fd7e14; }}
                    .risk-medium {{ background-color: #ffc107; color: #000; }}
                    .risk-low {{ background-color: #28a745; }}
                    .details {{ background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                    .detail-row {{ display: flex; justify-content: space-between; margin: 10px 0; }}
                    .detail-label {{ font-weight: bold; color: #495057; }}
                    .footer {{ background-color: #f8f9fa; padding: 20px; text-align: center; color: #6c757d; font-size: 12px; }}
                    .timestamp {{ color: #6c757d; font-size: 14px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🛡️ Wildlife Monitoring Alert</h1>
                        <p>Bandipur National Park • Government of Karnataka</p>
                    </div>
                    
                    <div class="content">
                        <h2>Hello {user_name},</h2>
                        
                        <div class="alert-box">
                            <h3 style="margin-top: 0;">🐾 Wildlife Detection Alert</h3>
                            <p>Our AI monitoring system has detected wildlife activity that requires your attention.</p>
                        </div>
                        
                        <div class="details">
                            <h4>Detection Details:</h4>
                            <div class="detail-row">
                                <span class="detail-label">Species:</span>
                                <span><strong>{detection_data['species']}</strong></span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Behavior:</span>
                                <span>{detection_data['behavior']}</span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Confidence:</span>
                                <span>{detection_data['confidence']:.1f}%</span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Location:</span>
                                <span>{detection_data['location']}</span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Risk Level:</span>
                                <span class="risk-level risk-{detection_data['risk_level'].lower()}">{detection_data['risk_level']}</span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Sensor ID:</span>
                                <span>{detection_data['sensor_id']}</span>
                            </div>
                            <div class="detail-row">
                                <span class="detail-label">Detection Time:</span>
                                <span class="timestamp">{detection_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S UTC')}</span>
                            </div>
                        </div>
                        
                        <div style="background-color: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0;">
                            <h4 style="margin-top: 0; color: #2d5a27;">📋 Recommended Actions:</h4>
                            <ul style="margin: 10px 0;">
                                <li>Check the dashboard for real-time updates</li>
                                <li>Verify the alert with nearby field personnel</li>
                                <li>Monitor the situation for the next 30 minutes</li>
                                <li>Report any human-wildlife conflict immediately</li>
                            </ul>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{os.getenv('DASHBOARD_URL', 'http://localhost:3000/dashboard')}" 
                               style="background-color: #2d5a27; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block;">
                                View Dashboard
                            </a>
                        </div>
                        
                        <p style="color: #6c757d; font-size: 14px;">
                            This is an automated alert from the Wildlife Monitoring System. 
                            Please do not reply to this email.
                        </p>
                    </div>
                    
                    <div class="footer">
                        <p><strong>Wildlife Monitoring System</strong></p>
                        <p>Bandipur National Park | Government of Karnataka | Forest Department</p>
                        <p>Emergency Contact: 1926 | Email: {os.getenv('EMERGENCY_EMAIL', 'emergency@wildlife.gov.in')}</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Plain text version for email clients that don't support HTML
            text_body = f"""
            Wildlife Monitoring Alert - {detection_data['species']} Detected
            
            Hello {user_name},
            
            Our AI monitoring system has detected wildlife activity:
            
            Species: {detection_data['species']}
            Behavior: {detection_data['behavior']}
            Confidence: {detection_data['confidence']:.1f}%
            Location: {detection_data['location']}
            Risk Level: {detection_data['risk_level']}
            Sensor ID: {detection_data['sensor_id']}
            Detection Time: {detection_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S UTC')}
            
            Recommended Actions:
            - Check the dashboard for real-time updates
            - Verify the alert with nearby field personnel
            - Monitor the situation for the next 30 minutes
            - Report any human-wildlife conflict immediately
            
            View Dashboard: {os.getenv('DASHBOARD_URL', 'http://localhost:3000/dashboard')}
            
            This is an automated alert from the Wildlife Monitoring System.
            
            Bandipur National Park | Government of Karnataka | Forest Department
            Emergency Contact: 1926
            """
            
            # Create message
            msg = MimeMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Attach parts
            msg.attach(MimeText(text_body, 'plain'))
            msg.attach(MimeText(html_body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Wildlife alert email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send wildlife alert email to {to_email}: {str(e)}")
            return False
    
    def send_daily_summary_email(self, to_email, user_name, summary_data):
        """Send daily summary email with detection statistics"""
        try:
            if not self.email_enabled:
                logger.info(f"Email sending disabled. Would send daily summary to {to_email}")
                return True
            
            subject = f"📊 Daily Wildlife Monitoring Summary - {datetime.now().strftime('%Y-%m-%d')}"
            
            # HTML email template for daily summary
            html_body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                    .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                    .header {{ background: linear-gradient(135deg, #2d5a27 0%, #4a7c59 100%); color: white; padding: 30px 20px; text-align: center; }}
                    .stats {{ display: flex; justify-content: space-around; padding: 20px; background-color: #f8f9fa; }}
                    .stat-box {{ text-align: center; }}
                    .stat-number {{ font-size: 24px; font-weight: bold; color: #2d5a27; }}
                    .stat-label {{ font-size: 12px; color: #6c757d; }}
                    .content {{ padding: 30px 20px; }}
                    .footer {{ background-color: #f8f9fa; padding: 20px; text-align: center; color: #6c757d; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>📊 Daily Wildlife Summary</h1>
                        <p>{datetime.now().strftime('%B %d, %Y')}</p>
                    </div>
                    
                    <div class="stats">
                        <div class="stat-box">
                            <div class="stat-number">{summary_data.get('total_detections', 0)}</div>
                            <div class="stat-label">Total Detections</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">{summary_data.get('active_alerts', 0)}</div>
                            <div class="stat-label">Active Alerts</div>
                        </div>
                        <div class="stat-box">
                            <div class="stat-number">{summary_data.get('species_count', 0)}</div>
                            <div class="stat-label">Species Detected</div>
                        </div>
                    </div>
                    
                    <div class="content">
                        <h2>Hello {user_name},</h2>
                        <p>Here's your daily wildlife monitoring summary for Bandipur National Park.</p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{os.getenv('DASHBOARD_URL', 'http://localhost:3000/dashboard')}" 
                               style="background-color: #2d5a27; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block;">
                                View Full Dashboard
                            </a>
                        </div>
                    </div>
                    
                    <div class="footer">
                        <p><strong>Wildlife Monitoring System</strong></p>
                        <p>Bandipur National Park | Government of Karnataka | Forest Department</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Create and send message
            msg = MimeMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            msg.attach(MimeText(html_body, 'html'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Daily summary email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send daily summary email to {to_email}: {str(e)}")
            return False

# Create global email service instance
email_service = EmailService()