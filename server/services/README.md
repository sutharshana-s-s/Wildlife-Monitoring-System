# Services

Core service modules for the wildlife monitoring system.

- `auto_retrain_service.py` - Automatic model retraining service
- `email_service.py` - Email notification service
- `supabase_storage.py` - Supabase storage manager
- `database.py` - Database interface
- `auth.py` - Authentication service

## Usage

These services are imported by the main Flask app:
```python
from services.auto_retrain_service import auto_retrain_service
from services.email_service import email_service
```
