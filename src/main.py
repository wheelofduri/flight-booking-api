import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from src.models.user import db
from src.models.flight import Flight, Booking, Airport
from src.routes.user import user_bp
from src.routes.flight import flight_bp
from src.routes.flight_tracker import flight_tracker_bp
from src.integrations.sentry_config import init_sentry, capture_message, test_sentry

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Initialize Sentry for error monitoring
sentry_initialized = init_sentry(app)

# Enable CORS for all routes
CORS(app, origins="*")

app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(flight_bp, url_prefix='/api')
app.register_blueprint(flight_tracker_bp)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'database': 'connected',
        'sentry': 'active' if sentry_initialized else 'disabled',
        'flight_tracker': 'active'
    })

@app.route('/api/test-sentry')
def test_sentry_endpoint():
    """Test endpoint to verify Sentry is working"""
    if sentry_initialized:
        try:
            # Test Sentry integration
            capture_message("Sentry test from API endpoint", level='info', extra={
                'endpoint': '/api/test-sentry',
                'test': True
            })
            
            return jsonify({
                'success': True,
                'message': 'Sentry test message sent successfully'
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    else:
        return jsonify({
            'success': False,
            'message': 'Sentry not configured. Set SENTRY_DSN environment variable.'
        }), 503

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return jsonify({
                'message': 'Flight Booking API',
                'version': '1.0.0',
                'status': 'active',
                'features': [
                    'Flight Management',
                    'Booking System',
                    'Airport Information',
                    'Real-time Flight Tracking',
                    'Error Monitoring' if sentry_initialized else 'Error Monitoring (Disabled)'
                ],
                'endpoints': {
                    'flights': '/api/flights',
                    'bookings': '/api/bookings',
                    'airports': '/api/airports',
                    'stats': '/api/stats',
                    'tracker': '/api/tracker/flights',
                    'health': '/health'
                }
            })

# Log successful startup
if sentry_initialized:
    capture_message("Flight Booking API started successfully", level='info', extra={
        'version': '1.0.0',
        'features': ['flight_management', 'booking_system', 'flight_tracking']
    })

if __name__ == '__main__':
    print("🚀 Starting Flight Booking API...")
    print("📊 Features: Flight Management, Booking System, Real-time Tracking")
    print("🔍 Sentry: Error monitoring and performance tracking")
    print("🌐 CORS: Enabled for all origins")
    app.run(host='0.0.0.0', port=5001, debug=True)
