from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import random
import string
import json
from src.models.flight import db, Flight, Booking, Airport

flight_bp = Blueprint('flight', __name__)

def generate_booking_reference():
    """Generate a 6-character booking reference"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

@flight_bp.route('/flights/search', methods=['GET'])
def search_flights():
    """Search for flights based on criteria"""
    try:
        departure = request.args.get('departure')
        arrival = request.args.get('arrival')
        date = request.args.get('date')
        passengers = int(request.args.get('passengers', 1))
        
        query = Flight.query
        
        if departure:
            query = query.filter(Flight.departure_airport == departure.upper())
        if arrival:
            query = query.filter(Flight.arrival_airport == arrival.upper())
        if date:
            search_date = datetime.fromisoformat(date).date()
            query = query.filter(db.func.date(Flight.departure_time) == search_date)
        
        # Only show flights with available seats
        query = query.filter(Flight.available_seats >= passengers)
        
        flights = query.order_by(Flight.departure_time).all()
        
        return jsonify({
            'success': True,
            'flights': [flight.to_dict() for flight in flights],
            'count': len(flights)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/flights', methods=['GET'])
def get_all_flights():
    """Get all flights with optional filtering"""
    try:
        airline = request.args.get('airline')
        status = request.args.get('status')
        limit = int(request.args.get('limit', 50))
        
        query = Flight.query
        
        if airline:
            query = query.filter(Flight.airline_code == airline.upper())
        if status:
            query = query.filter(Flight.status == status)
        
        flights = query.order_by(Flight.departure_time).limit(limit).all()
        
        return jsonify({
            'success': True,
            'flights': [flight.to_dict() for flight in flights],
            'count': len(flights)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/flights/<flight_id>', methods=['GET'])
def get_flight(flight_id):
    """Get a specific flight by ID"""
    try:
        flight = Flight.query.get(flight_id)
        if not flight:
            return jsonify({'success': False, 'error': 'Flight not found'}), 404
        
        return jsonify({
            'success': True,
            'flight': flight.to_dict()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/flights', methods=['POST'])
def create_flight():
    """Create a new flight"""
    try:
        data = request.get_json()
        
        flight = Flight(
            flight_number=data['flight_number'],
            airline_code=data['airline_code'],
            airline_name=data['airline_name'],
            departure_airport=data['departure_airport'],
            arrival_airport=data['arrival_airport'],
            departure_city=data['departure_city'],
            arrival_city=data['arrival_city'],
            departure_time=datetime.fromisoformat(data['departure_time']),
            arrival_time=datetime.fromisoformat(data['arrival_time']),
            duration_minutes=data['duration_minutes'],
            aircraft_type=data['aircraft_type'],
            total_seats=data['total_seats'],
            available_seats=data.get('available_seats', data['total_seats']),
            economy_price=data['economy_price'],
            business_price=data.get('business_price'),
            first_price=data.get('first_price'),
            status=data.get('status', 'scheduled'),
            gate=data.get('gate'),
            terminal=data.get('terminal'),
            lounge_access_available=data.get('lounge_access_available', False),
            lounge_price=data.get('lounge_price'),
            special_offers=json.dumps(data.get('special_offers', []))
        )
        
        db.session.add(flight)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'flight': flight.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/flights/<flight_id>', methods=['PUT'])
def update_flight(flight_id):
    """Update a flight"""
    try:
        flight = Flight.query.get(flight_id)
        if not flight:
            return jsonify({'success': False, 'error': 'Flight not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        for field in ['status', 'gate', 'terminal', 'available_seats']:
            if field in data:
                setattr(flight, field, data[field])
        
        flight.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'flight': flight.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/bookings', methods=['POST'])
def create_booking():
    """Create a new booking"""
    try:
        data = request.get_json()
        
        # Check if flight exists and has available seats
        flight = Flight.query.get(data['flight_id'])
        if not flight:
            return jsonify({'success': False, 'error': 'Flight not found'}), 404
        
        num_passengers = data.get('num_passengers', 1)
        if flight.available_seats < num_passengers:
            return jsonify({'success': False, 'error': 'Not enough available seats'}), 400
        
        # Calculate pricing
        seat_class = data['seat_class']
        if seat_class == 'economy':
            base_price = flight.economy_price * num_passengers
        elif seat_class == 'business':
            base_price = flight.business_price * num_passengers if flight.business_price else flight.economy_price * 2 * num_passengers
        elif seat_class == 'first':
            base_price = flight.first_price * num_passengers if flight.first_price else flight.economy_price * 3 * num_passengers
        else:
            base_price = flight.economy_price * num_passengers
        
        # Add lounge access if requested
        lounge_access = data.get('lounge_access', False)
        lounge_price = 0
        if lounge_access and flight.lounge_access_available:
            lounge_price = (flight.lounge_price or 20.0) * num_passengers
        
        total_price = base_price + lounge_price
        
        # Generate unique booking reference
        booking_reference = generate_booking_reference()
        while Booking.query.filter_by(booking_reference=booking_reference).first():
            booking_reference = generate_booking_reference()
        
        booking = Booking(
            booking_reference=booking_reference,
            flight_id=data['flight_id'],
            passenger_name=data['passenger_name'],
            passenger_email=data['passenger_email'],
            passenger_phone=data.get('passenger_phone'),
            seat_class=seat_class,
            num_passengers=num_passengers,
            base_price=base_price,
            lounge_access=lounge_access,
            lounge_price=lounge_price if lounge_access else None,
            total_price=total_price
        )
        
        # Update available seats
        flight.available_seats -= num_passengers
        
        db.session.add(booking)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'booking': booking.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/bookings/<booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get a booking by ID"""
    try:
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'success': False, 'error': 'Booking not found'}), 404
        
        return jsonify({
            'success': True,
            'booking': booking.to_dict()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/bookings/reference/<reference>', methods=['GET'])
def get_booking_by_reference(reference):
    """Get a booking by reference number"""
    try:
        booking = Booking.query.filter_by(booking_reference=reference.upper()).first()
        if not booking:
            return jsonify({'success': False, 'error': 'Booking not found'}), 404
        
        return jsonify({
            'success': True,
            'booking': booking.to_dict()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/bookings/<booking_id>/checkin', methods=['POST'])
def checkin_booking(booking_id):
    """Check in a booking"""
    try:
        booking = Booking.query.get(booking_id)
        if not booking:
            return jsonify({'success': False, 'error': 'Booking not found'}), 404
        
        if booking.status == 'checked_in':
            return jsonify({'success': False, 'error': 'Already checked in'}), 400
        
        # Assign seat if not already assigned
        if not booking.seat_number:
            # Simple seat assignment logic
            seat_prefix = 'A' if booking.seat_class == 'first' else 'B' if booking.seat_class == 'business' else 'E'
            seat_number = random.randint(1, 30)
            booking.seat_number = f"{seat_prefix}{seat_number}"
        
        booking.status = 'checked_in'
        booking.check_in_time = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'booking': booking.to_dict(),
            'message': 'Check-in successful'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/airports', methods=['GET'])
def get_airports():
    """Get all airports"""
    try:
        airports = Airport.query.order_by(Airport.city).all()
        
        return jsonify({
            'success': True,
            'airports': [airport.to_dict() for airport in airports],
            'count': len(airports)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/airports', methods=['POST'])
def create_airport():
    """Create a new airport"""
    try:
        data = request.get_json()
        
        airport = Airport(
            iata_code=data['iata_code'].upper(),
            icao_code=data.get('icao_code', '').upper() if data.get('icao_code') else None,
            name=data['name'],
            city=data['city'],
            country=data['country'],
            timezone=data['timezone'],
            latitude=data.get('latitude'),
            longitude=data.get('longitude')
        )
        
        db.session.add(airport)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'airport': airport.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 400

@flight_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get flight booking statistics"""
    try:
        total_flights = Flight.query.count()
        total_bookings = Booking.query.count()
        total_airports = Airport.query.count()
        
        # Flights by airline
        airline_stats = db.session.query(
            Flight.airline_code,
            Flight.airline_name,
            db.func.count(Flight.id).label('flight_count')
        ).group_by(Flight.airline_code, Flight.airline_name).all()
        
        # Bookings by status
        booking_stats = db.session.query(
            Booking.status,
            db.func.count(Booking.id).label('booking_count')
        ).group_by(Booking.status).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_flights': total_flights,
                'total_bookings': total_bookings,
                'total_airports': total_airports,
                'airlines': [{'code': stat[0], 'name': stat[1], 'flights': stat[2]} for stat in airline_stats],
                'booking_status': [{'status': stat[0], 'count': stat[1]} for stat in booking_stats]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

