from src.models.user import db
from datetime import datetime
import uuid

class Flight(db.Model):
    __tablename__ = 'flights'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    flight_number = db.Column(db.String(10), nullable=False, unique=True)
    airline_code = db.Column(db.String(3), nullable=False)
    airline_name = db.Column(db.String(100), nullable=False)
    
    # Route information
    departure_airport = db.Column(db.String(3), nullable=False)  # IATA code
    arrival_airport = db.Column(db.String(3), nullable=False)    # IATA code
    departure_city = db.Column(db.String(100), nullable=False)
    arrival_city = db.Column(db.String(100), nullable=False)
    
    # Schedule
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    
    # Aircraft and capacity
    aircraft_type = db.Column(db.String(50), nullable=False)
    total_seats = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    
    # Pricing
    economy_price = db.Column(db.Float, nullable=False)
    business_price = db.Column(db.Float, nullable=True)
    first_price = db.Column(db.Float, nullable=True)
    
    # Status
    status = db.Column(db.String(20), nullable=False, default='scheduled')  # scheduled, boarding, departed, arrived, cancelled, delayed
    gate = db.Column(db.String(10), nullable=True)
    terminal = db.Column(db.String(5), nullable=True)
    
    # Special features (for BahajAirways)
    lounge_access_available = db.Column(db.Boolean, default=False)
    lounge_price = db.Column(db.Float, nullable=True)
    special_offers = db.Column(db.Text, nullable=True)  # JSON string
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'flight_number': self.flight_number,
            'airline_code': self.airline_code,
            'airline_name': self.airline_name,
            'departure_airport': self.departure_airport,
            'arrival_airport': self.arrival_airport,
            'departure_city': self.departure_city,
            'arrival_city': self.arrival_city,
            'departure_time': self.departure_time.isoformat() if self.departure_time else None,
            'arrival_time': self.arrival_time.isoformat() if self.arrival_time else None,
            'duration_minutes': self.duration_minutes,
            'aircraft_type': self.aircraft_type,
            'total_seats': self.total_seats,
            'available_seats': self.available_seats,
            'economy_price': self.economy_price,
            'business_price': self.business_price,
            'first_price': self.first_price,
            'status': self.status,
            'gate': self.gate,
            'terminal': self.terminal,
            'lounge_access_available': self.lounge_access_available,
            'lounge_price': self.lounge_price,
            'special_offers': self.special_offers,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Booking(db.Model):
    __tablename__ = 'bookings'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    booking_reference = db.Column(db.String(6), nullable=False, unique=True)
    flight_id = db.Column(db.String(36), db.ForeignKey('flights.id'), nullable=False)
    
    # Passenger information
    passenger_name = db.Column(db.String(200), nullable=False)
    passenger_email = db.Column(db.String(200), nullable=False)
    passenger_phone = db.Column(db.String(20), nullable=True)
    
    # Booking details
    seat_class = db.Column(db.String(20), nullable=False)  # economy, business, first
    seat_number = db.Column(db.String(5), nullable=True)
    num_passengers = db.Column(db.Integer, nullable=False, default=1)
    
    # Pricing
    base_price = db.Column(db.Float, nullable=False)
    lounge_access = db.Column(db.Boolean, default=False)
    lounge_price = db.Column(db.Float, nullable=True)
    total_price = db.Column(db.Float, nullable=False)
    
    # Status
    status = db.Column(db.String(20), nullable=False, default='confirmed')  # confirmed, checked_in, cancelled
    check_in_time = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    flight = db.relationship('Flight', backref='bookings')
    
    def to_dict(self):
        return {
            'id': self.id,
            'booking_reference': self.booking_reference,
            'flight_id': self.flight_id,
            'passenger_name': self.passenger_name,
            'passenger_email': self.passenger_email,
            'passenger_phone': self.passenger_phone,
            'seat_class': self.seat_class,
            'seat_number': self.seat_number,
            'num_passengers': self.num_passengers,
            'base_price': self.base_price,
            'lounge_access': self.lounge_access,
            'lounge_price': self.lounge_price,
            'total_price': self.total_price,
            'status': self.status,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'flight': self.flight.to_dict() if self.flight else None
        }

class Airport(db.Model):
    __tablename__ = 'airports'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    iata_code = db.Column(db.String(3), nullable=False, unique=True)
    icao_code = db.Column(db.String(4), nullable=True)
    name = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    timezone = db.Column(db.String(50), nullable=False)
    
    # Coordinates
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'iata_code': self.iata_code,
            'icao_code': self.icao_code,
            'name': self.name,
            'city': self.city,
            'country': self.country,
            'timezone': self.timezone,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

