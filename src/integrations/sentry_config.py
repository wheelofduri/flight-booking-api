"""
Sentry Configuration for Flask Backend
"""

import os
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

def init_sentry(app=None):
    """Initialize Sentry for error monitoring"""
    
    # Get Sentry DSN from environment variable
    sentry_dsn = os.getenv('SENTRY_DSN')
    
    if not sentry_dsn:
        print("⚠️  Sentry DSN not configured. Error monitoring disabled.")
        print("   Set SENTRY_DSN environment variable to enable Sentry.")
        return False
    
    try:
        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[
                FlaskIntegration(
                    transaction_style='endpoint'
                ),
                SqlalchemyIntegration()
            ],
            # Set traces_sample_rate to 1.0 to capture 100%
            # of transactions for performance monitoring.
            # We recommend adjusting this value in production.
            traces_sample_rate=1.0,
            
            # Set profiles_sample_rate to 1.0 to profile 100%
            # of sampled transactions.
            # We recommend adjusting this value in production.
            profiles_sample_rate=1.0,
            
            # Environment
            environment=os.getenv('FLASK_ENV', 'development'),
            
            # Release tracking
            release=os.getenv('APP_VERSION', '1.0.0'),
            
            # Additional options
            attach_stacktrace=True,
            send_default_pii=False,  # Don't send personally identifiable information
            
            # Before send hook to filter sensitive data
            before_send=before_send_filter
        )
        
        print("✅ Sentry initialized successfully for error monitoring")
        return True
        
    except Exception as e:
        print(f"❌ Failed to initialize Sentry: {e}")
        return False

def before_send_filter(event, hint):
    """Filter sensitive data before sending to Sentry"""
    
    # Remove sensitive headers
    if 'request' in event and 'headers' in event['request']:
        headers = event['request']['headers']
        sensitive_headers = ['authorization', 'cookie', 'x-api-key']
        
        for header in sensitive_headers:
            if header in headers:
                headers[header] = '[Filtered]'
    
    # Remove sensitive form data
    if 'request' in event and 'data' in event['request']:
        data = event['request']['data']
        if isinstance(data, dict):
            sensitive_fields = ['password', 'token', 'api_key', 'secret']
            for field in sensitive_fields:
                if field in data:
                    data[field] = '[Filtered]'
    
    return event

def capture_message(message, level='info', extra=None):
    """Capture a custom message to Sentry"""
    try:
        sentry_sdk.capture_message(message, level=level, extra=extra)
    except Exception as e:
        print(f"Failed to capture message to Sentry: {e}")

def capture_exception(exception, extra=None):
    """Capture an exception to Sentry"""
    try:
        sentry_sdk.capture_exception(exception, extra=extra)
    except Exception as e:
        print(f"Failed to capture exception to Sentry: {e}")

def add_breadcrumb(message, category='custom', level='info', data=None):
    """Add a breadcrumb to Sentry"""
    try:
        sentry_sdk.add_breadcrumb(
            message=message,
            category=category,
            level=level,
            data=data or {}
        )
    except Exception as e:
        print(f"Failed to add breadcrumb to Sentry: {e}")

def set_user_context(user_id=None, email=None, username=None, extra=None):
    """Set user context for Sentry"""
    try:
        with sentry_sdk.configure_scope() as scope:
            scope.user = {
                'id': user_id,
                'email': email,
                'username': username,
                **(extra or {})
            }
    except Exception as e:
        print(f"Failed to set user context in Sentry: {e}")

def set_tag(key, value):
    """Set a tag in Sentry"""
    try:
        with sentry_sdk.configure_scope() as scope:
            scope.set_tag(key, value)
    except Exception as e:
        print(f"Failed to set tag in Sentry: {e}")

def set_context(key, context):
    """Set additional context in Sentry"""
    try:
        with sentry_sdk.configure_scope() as scope:
            scope.set_context(key, context)
    except Exception as e:
        print(f"Failed to set context in Sentry: {e}")

# Decorator for monitoring function performance
def monitor_performance(operation_name):
    """Decorator to monitor function performance"""
    def decorator(func):
        def performance_wrapper(*args, **kwargs):
            with sentry_sdk.start_transaction(op="function", name=operation_name):
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    capture_exception(e, extra={
                        'function': func.__name__,
                        'operation': operation_name,
                        'args': str(args)[:200],  # Limit args length
                        'kwargs': str(kwargs)[:200]  # Limit kwargs length
                    })
                    raise
        return performance_wrapper
    return decorator

# Test function to verify Sentry is working
def test_sentry():
    """Test Sentry integration"""
    try:
        # Test message capture
        capture_message("Sentry test message", level='info', extra={
            'test': True,
            'component': 'flight-booking-api'
        })
        
        # Test breadcrumb
        add_breadcrumb(
            message="Sentry test breadcrumb",
            category="test",
            level="info",
            data={'test': True}
        )
        
        print("✅ Sentry test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Sentry test failed: {e}")
        return False

