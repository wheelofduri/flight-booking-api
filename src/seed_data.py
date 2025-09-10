#!/usr/bin/env python3
"""
Seed script to populate the database with sample data
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime, timedelta
import json
from src.models.flight import db, Flight, Airport
from src.main import app

def seed_airports():
    """Add sample airports"""
    airports_data = [
        {
            'iata_code': 'SIN',
            'icao_code': 'WSSS',
            'name': 'Singapore Changi Airport',
            'city': 'Singapore',
            'country': 'Singapore',
            'timezone': 'Asia/Singapore',
            'latitude': 1.3644,
            'longitude': 103.9915
        },
        {
            'iata_code': 'LHR',
            'icao_code': 'EGLL',
            'name': 'London Heathrow Airport',
            'city': 'London',
            'country': 'United Kingdom',
            'timezone': 'Europe/London',
            'latitude': 51.4700,
            'longitude': -0.4543
        },
        {
            'iata_code': 'NRT',
            'icao_code': 'RJAA',
            'name': 'Narita International Airport',
            'city': 'Tokyo',
            'country': 'Japan',
            'timezone': 'Asia/Tokyo',
            'latitude': 35.7647,
            'longitude': 140.3864
        },
        {
            'iata_code': 'DXB',
            'icao_code': 'OMDB',
            'name': 'Dubai International Airport',
            'city': 'Dubai',
            'country': 'United Arab Emirates',
            'timezone': 'Asia/Dubai',
            'latitude': 25.2532,
            'longitude': 55.3657
        },
        {
            'iata_code': 'SYD',
            'icao_code': 'YSSY',
            'name': 'Sydney Kingsford Smith Airport',
            'city': 'Sydney',
            'country': 'Australia',
            'timezone': 'Australia/Sydney',
            'latitude': -33.9399,
            'longitude': 151.1753
        },
        {
            'iata_code': 'BKK',
            'icao_code': 'VTBS',
            'name': 'Suvarnabhumi Airport',
            'city': 'Bangkok',
            'country': 'Thailand',
            'timezone': 'Asia/Bangkok',
            'latitude': 13.6900,
            'longitude': 100.7501
        },
        {
            'iata_code': 'HKG',
            'icao_code': 'VHHH',
            'name': 'Hong Kong International Airport',
            'city': 'Hong Kong',
            'country': 'Hong Kong',
            'timezone': 'Asia/Hong_Kong',
            'latitude': 22.3080,
            'longitude': 113.9185
        },
        {
            'iata_code': 'JFK',
            'icao_code': 'KJFK',
            'name': 'John F. Kennedy International Airport',
            'city': 'New York',
            'country': 'United States',
            'timezone': 'America/New_York',
            'latitude': 40.6413,
            'longitude': -73.7781
        }
    ]
    
    for airport_data in airports_data:
        existing = Airport.query.filter_by(iata_code=airport_data['iata_code']).first()
        if not existing:
            airport = Airport(**airport_data)
            db.session.add(airport)
    
    db.session.commit()
    print(f"Added {len(airports_data)} airports")

def seed_flights():
    """Add sample flights"""
    base_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    
    flights_data = [
        # BahajAirways flights
        {
            'flight_number': 'BA123',
            'airline_code': 'BA',
            'airline_name': 'BahajAirways',
            'departure_airport': 'SIN',
            'arrival_airport': 'LHR',
            'departure_city': 'Singapore',
            'arrival_city': 'London',
            'departure_time': base_time + timedelta(hours=6, minutes=30),
            'arrival_time': base_time + timedelta(hours=19, minutes=45),
            'duration_minutes': 795,  # 13h 15m
            'aircraft_type': 'Airbus A350-900',
            'total_seats': 325,
            'available_seats': 280,
            'economy_price': 899.00,
            'business_price': 2499.00,
            'first_price': 4999.00,
            'status': 'scheduled',
            'gate': 'A12',
            'terminal': '1',
            'lounge_access_available': True,
            'lounge_price': 20.00,
            'special_offers': json.dumps(['Complimentary mini Blåhaj plush toy', 'Shark Week Special - 15% off'])
        },
        {
            'flight_number': 'BA456',
            'airline_code': 'BA',
            'airline_name': 'BahajAirways',
            'departure_airport': 'SIN',
            'arrival_airport': 'SYD',
            'departure_city': 'Singapore',
            'arrival_city': 'Sydney',
            'departure_time': base_time + timedelta(hours=10, minutes=15),
            'arrival_time': base_time + timedelta(hours=18, minutes=30),
            'duration_minutes': 495,  # 8h 15m
            'aircraft_type': 'Boeing 787-9',
            'total_seats': 290,
            'available_seats': 245,
            'economy_price': 649.00,
            'business_price': 1899.00,
            'first_price': 3499.00,
            'status': 'boarding',
            'gate': 'B8',
            'terminal': '1',
            'lounge_access_available': True,
            'lounge_price': 20.00,
            'special_offers': json.dumps(['Budget luxury experience', 'Shark-themed amenities'])
        },
        # Singapore Airlines flights
        {
            'flight_number': 'SQ321',
            'airline_code': 'SQ',
            'airline_name': 'Singapore Airlines',
            'departure_airport': 'SIN',
            'arrival_airport': 'NRT',
            'departure_city': 'Singapore',
            'arrival_city': 'Tokyo',
            'departure_time': base_time + timedelta(hours=7, minutes=45),
            'arrival_time': base_time + timedelta(hours=15, minutes=20),
            'duration_minutes': 455,  # 7h 35m
            'aircraft_type': 'Airbus A380',
            'total_seats': 471,
            'available_seats': 420,
            'economy_price': 799.00,
            'business_price': 2899.00,
            'first_price': 5999.00,
            'status': 'scheduled',
            'gate': 'C15',
            'terminal': '3',
            'lounge_access_available': False,
            'lounge_price': None,
            'special_offers': json.dumps(['Premium service', 'Award-winning cuisine'])
        },
        # Emirates flights
        {
            'flight_number': 'EK354',
            'airline_code': 'EK',
            'airline_name': 'Emirates',
            'departure_airport': 'SIN',
            'arrival_airport': 'DXB',
            'departure_city': 'Singapore',
            'arrival_city': 'Dubai',
            'departure_time': base_time + timedelta(hours=8, minutes=20),
            'arrival_time': base_time + timedelta(hours=15, minutes=45),
            'duration_minutes': 445,  # 7h 25m
            'aircraft_type': 'Boeing 777-300ER',
            'total_seats': 354,
            'available_seats': 298,
            'economy_price': 749.00,
            'business_price': 2199.00,
            'first_price': 4799.00,
            'status': 'delayed',
            'gate': 'D22',
            'terminal': '1',
            'lounge_access_available': False,
            'lounge_price': None,
            'special_offers': json.dumps(['ICE entertainment system', 'Gourmet dining'])
        },
        # Qantas flights
        {
            'flight_number': 'QF82',
            'airline_code': 'QF',
            'airline_name': 'Qantas',
            'departure_airport': 'SIN',
            'arrival_airport': 'SYD',
            'departure_city': 'Singapore',
            'arrival_city': 'Sydney',
            'departure_time': base_time + timedelta(hours=12, minutes=30),
            'arrival_time': base_time + timedelta(hours=20, minutes=45),
            'duration_minutes': 495,  # 8h 15m
            'aircraft_type': 'Airbus A330-300',
            'total_seats': 297,
            'available_seats': 267,
            'economy_price': 689.00,
            'business_price': 1999.00,
            'first_price': None,
            'status': 'scheduled',
            'gate': 'E18',
            'terminal': '1',
            'lounge_access_available': False,
            'lounge_price': None,
            'special_offers': json.dumps(['Australian hospitality', 'Frequent flyer benefits'])
        },
        # Thai Airways flights
        {
            'flight_number': 'TG405',
            'airline_code': 'TG',
            'airline_name': 'Thai Airways',
            'departure_airport': 'SIN',
            'arrival_airport': 'BKK',
            'departure_city': 'Singapore',
            'arrival_city': 'Bangkok',
            'departure_time': base_time + timedelta(hours=14, minutes=15),
            'arrival_time': base_time + timedelta(hours=16, minutes=45),
            'duration_minutes': 150,  # 2h 30m
            'aircraft_type': 'Boeing 737-800',
            'total_seats': 162,
            'available_seats': 142,
            'economy_price': 299.00,
            'business_price': 799.00,
            'first_price': None,
            'status': 'scheduled',
            'gate': 'F12',
            'terminal': '1',
            'lounge_access_available': False,
            'lounge_price': None,
            'special_offers': json.dumps(['Thai cuisine', 'Royal Orchid Service'])
        },
        # Cathay Pacific flights
        {
            'flight_number': 'CX715',
            'airline_code': 'CX',
            'airline_name': 'Cathay Pacific',
            'departure_airport': 'SIN',
            'arrival_airport': 'HKG',
            'departure_city': 'Singapore',
            'arrival_city': 'Hong Kong',
            'departure_time': base_time + timedelta(hours=16, minutes=45),
            'arrival_time': base_time + timedelta(hours=20, minutes=30),
            'duration_minutes': 225,  # 3h 45m
            'aircraft_type': 'Airbus A321',
            'total_seats': 188,
            'available_seats': 165,
            'economy_price': 399.00,
            'business_price': 1199.00,
            'first_price': None,
            'status': 'scheduled',
            'gate': 'G8',
            'terminal': '1',
            'lounge_access_available': False,
            'lounge_price': None,
            'special_offers': json.dumps(['Asia\'s World City', 'Premium connectivity'])
        }
    ]
    
    for flight_data in flights_data:
        existing = Flight.query.filter_by(flight_number=flight_data['flight_number']).first()
        if not existing:
            flight = Flight(**flight_data)
            db.session.add(flight)
    
    db.session.commit()
    print(f"Added {len(flights_data)} flights")

def main():
    """Run the seed script"""
    with app.app_context():
        print("Seeding database with sample data...")
        
        # Create tables if they don't exist
        db.create_all()
        
        # Seed data
        seed_airports()
        seed_flights()
        
        print("Database seeding completed!")

if __name__ == '__main__':
    main()

