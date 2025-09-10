"""
Flight Tracker API Routes
"""

from flask import Blueprint, jsonify, request
from ..integrations.flight_tracker import flight_tracker
from ..integrations.sentry_config import capture_exception, add_breadcrumb

flight_tracker_bp = Blueprint('flight_tracker', __name__)

@flight_tracker_bp.route('/api/tracker/status', methods=['GET'])
def tracker_status():
    """Get flight tracker API status"""
    try:
        add_breadcrumb("Getting flight tracker status", category="api", level="info")
        
        status = flight_tracker.get_api_status()
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        capture_exception(e, extra={'endpoint': 'tracker_status'})
        return jsonify({
            'success': False,
            'error': 'Failed to get tracker status'
        }), 500

@flight_tracker_bp.route('/api/tracker/flights', methods=['GET'])
def tracker_flights():
    """Get real-time flight data"""
    try:
        # Get query parameters
        limit = request.args.get('limit', 10, type=int)
        airline_iata = request.args.get('airline', None)
        
        # Validate limit
        if limit > 100:
            limit = 100
        elif limit < 1:
            limit = 10
        
        add_breadcrumb(
            f"Getting real-time flights (limit: {limit}, airline: {airline_iata})",
            category="api",
            level="info"
        )
        
        result = flight_tracker.get_real_time_flights(limit=limit, airline_iata=airline_iata)
        
        return jsonify({
            'success': result['success'],
            'data': result['data'],
            'pagination': result.get('pagination', {}),
            'source': result.get('source', 'unknown'),
            'count': len(result['data']) if result['data'] else 0
        })
        
    except Exception as e:
        capture_exception(e, extra={
            'endpoint': 'real_time_flights',
            'limit': limit,
            'airline_iata': airline_iata
        })
        return jsonify({
            'success': False,
            'error': 'Failed to get real-time flights'
        }), 500

@flight_tracker_bp.route('/api/tracker/flight/<flight_number>', methods=['GET'])
def tracker_flight_details(flight_number):
    """Get details for a specific flight"""
    try:
        add_breadcrumb(
            f"Getting flight details for {flight_number}",
            category="api",
            level="info"
        )
        
        result = flight_tracker.get_flight_by_number(flight_number)
        
        if result['success'] and result['data']:
            return jsonify({
                'success': True,
                'data': result['data'],
                'source': result.get('source', 'unknown')
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Flight not found',
                'flight_number': flight_number
            }), 404
        
    except Exception as e:
        capture_exception(e, extra={
            'endpoint': 'flight_details',
            'flight_number': flight_number
        })
        return jsonify({
            'success': False,
            'error': 'Failed to get flight details'
        }), 500

@flight_tracker_bp.route('/api/tracker/airport/<airport_iata>/flights', methods=['GET'])
def tracker_airport_flights(airport_iata):
    """Get flights for a specific airport"""
    try:
        # Get query parameters
        flight_type = request.args.get('type', 'departure')  # departure or arrival
        limit = request.args.get('limit', 10, type=int)
        
        # Validate parameters
        if flight_type not in ['departure', 'arrival']:
            return jsonify({
                'success': False,
                'error': 'Invalid flight type. Use "departure" or "arrival"'
            }), 400
        
        if limit > 100:
            limit = 100
        elif limit < 1:
            limit = 10
        
        add_breadcrumb(
            f"Getting {flight_type} flights for {airport_iata} (limit: {limit})",
            category="api",
            level="info"
        )
        
        result = flight_tracker.get_airport_flights(
            airport_iata=airport_iata,
            flight_type=flight_type,
            limit=limit
        )
        
        return jsonify({
            'success': result['success'],
            'data': result['data'],
            'pagination': result.get('pagination', {}),
            'source': result.get('source', 'unknown'),
            'airport': airport_iata,
            'type': flight_type,
            'count': len(result['data']) if result['data'] else 0
        })
        
    except Exception as e:
        capture_exception(e, extra={
            'endpoint': 'airport_flights',
            'airport_iata': airport_iata,
            'flight_type': flight_type,
            'limit': limit
        })
        return jsonify({
            'success': False,
            'error': 'Failed to get airport flights'
        }), 500

@flight_tracker_bp.route('/api/tracker/bahaj/flights', methods=['GET'])
def tracker_bahaj_flights():
    """Get BahajAirways flights specifically"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        add_breadcrumb(
            f"Getting BahajAirways flights (limit: {limit})",
            category="api",
            level="info"
        )
        
        result = flight_tracker.get_real_time_flights(limit=limit, airline_iata='BA')
        
        # Add BahajAirways specific information
        if result['success'] and result['data']:
            for flight in result['data']:
                if flight['airline']['iata'] == 'BA':
                    # Add BahajAirways specific features
                    flight['bahaj_features'] = {
                        'lounge_access_available': True,
                        'lounge_price': 20,
                        'shark_themed_amenities': True,
                        'complimentary_blahaj': True,
                        'special_offers': [
                            'Shark Week Special - 15% off',
                            'Complimentary mini Blåhaj plush toy'
                        ]
                    }
        
        return jsonify({
            'success': result['success'],
            'data': result['data'],
            'pagination': result.get('pagination', {}),
            'source': result.get('source', 'unknown'),
            'airline': 'BahajAirways',
            'count': len(result['data']) if result['data'] else 0
        })
        
    except Exception as e:
        capture_exception(e, extra={
            'endpoint': 'bahaj_flights',
            'limit': limit
        })
        return jsonify({
            'success': False,
            'error': 'Failed to get BahajAirways flights'
        }), 500

@flight_tracker_bp.route('/api/tracker/live/<flight_number>', methods=['GET'])
def tracker_live_position(flight_number):
    """Get live position data for a flight"""
    try:
        add_breadcrumb(
            f"Getting live position for {flight_number}",
            category="api",
            level="info"
        )
        
        result = flight_tracker.get_flight_by_number(flight_number)
        
        if result['success'] and result['data']:
            flight_data = result['data']
            live_data = flight_data.get('live')
            
            if live_data:
                return jsonify({
                    'success': True,
                    'data': {
                        'flight_number': flight_number,
                        'position': {
                            'latitude': live_data.get('latitude'),
                            'longitude': live_data.get('longitude'),
                            'altitude': live_data.get('altitude'),
                            'direction': live_data.get('direction'),
                            'speed_horizontal': live_data.get('speed_horizontal'),
                            'speed_vertical': live_data.get('speed_vertical'),
                            'is_ground': live_data.get('is_ground', False)
                        },
                        'last_updated': live_data.get('updated'),
                        'aircraft': flight_data.get('aircraft', {}),
                        'status': flight_data.get('flight_status')
                    },
                    'source': result.get('source', 'unknown')
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Live position data not available',
                    'flight_number': flight_number
                }), 404
        else:
            return jsonify({
                'success': False,
                'error': 'Flight not found',
                'flight_number': flight_number
            }), 404
        
    except Exception as e:
        capture_exception(e, extra={
            'endpoint': 'live_flight_position',
            'flight_number': flight_number
        })
        return jsonify({
            'success': False,
            'error': 'Failed to get live flight position'
        }), 500

