"""
Flight Tracker API Integration
Supports both AviationStack API and simulated data for demo purposes
"""

import requests
import json
import os
from datetime import datetime, timedelta
import random

class FlightTracker:
    def __init__(self):
        self.api_key = os.getenv('AVIATIONSTACK_API_KEY')
        self.base_url = 'http://api.aviationstack.com/v1'
        self.use_simulation = not self.api_key  # Use simulation if no API key
        
    def get_real_time_flights(self, limit=10, airline_iata=None):
        """Get real-time flight data"""
        if self.use_simulation:
            return self._get_simulated_flights(limit, airline_iata)
        
        try:
            params = {
                'access_key': self.api_key,
                'limit': limit
            }
            
            if airline_iata:
                params['airline_iata'] = airline_iata
                
            response = requests.get(f"{self.base_url}/flights", params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return {
                'success': True,
                'data': data.get('data', []),
                'pagination': data.get('pagination', {}),
                'source': 'aviationstack'
            }
            
        except requests.exceptions.RequestException as e:
            print(f"AviationStack API error: {e}")
            # Fallback to simulation on API error
            return self._get_simulated_flights(limit, airline_iata)
    
    def get_flight_by_number(self, flight_number):
        """Get specific flight by flight number"""
        if self.use_simulation:
            return self._get_simulated_flight_by_number(flight_number)
        
        try:
            params = {
                'access_key': self.api_key,
                'flight_iata': flight_number
            }
            
            response = requests.get(f"{self.base_url}/flights", params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            flights = data.get('data', [])
            
            return {
                'success': True,
                'data': flights[0] if flights else None,
                'source': 'aviationstack'
            }
            
        except requests.exceptions.RequestException as e:
            print(f"AviationStack API error: {e}")
            return self._get_simulated_flight_by_number(flight_number)
    
    def get_airport_flights(self, airport_iata, flight_type='departure', limit=10):
        """Get flights for a specific airport"""
        if self.use_simulation:
            return self._get_simulated_airport_flights(airport_iata, flight_type, limit)
        
        try:
            params = {
                'access_key': self.api_key,
                'limit': limit
            }
            
            if flight_type == 'departure':
                params['dep_iata'] = airport_iata
            else:
                params['arr_iata'] = airport_iata
                
            response = requests.get(f"{self.base_url}/flights", params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return {
                'success': True,
                'data': data.get('data', []),
                'pagination': data.get('pagination', {}),
                'source': 'aviationstack'
            }
            
        except requests.exceptions.RequestException as e:
            print(f"AviationStack API error: {e}")
            return self._get_simulated_airport_flights(airport_iata, flight_type, limit)
    
    def _get_simulated_flights(self, limit=10, airline_iata=None):
        """Generate simulated flight data for demo purposes"""
        airlines = [
            {'iata': 'BA', 'name': 'BahajAirways', 'icao': 'BAJ'},
            {'iata': 'SQ', 'name': 'Singapore Airlines', 'icao': 'SIA'},
            {'iata': 'EK', 'name': 'Emirates', 'icao': 'UAE'},
            {'iata': 'QF', 'name': 'Qantas', 'icao': 'QFA'},
            {'iata': 'TG', 'name': 'Thai Airways', 'icao': 'THA'},
            {'iata': 'CX', 'name': 'Cathay Pacific', 'icao': 'CPA'},
            {'iata': 'JL', 'name': 'Japan Airlines', 'icao': 'JAL'},
            {'iata': 'UA', 'name': 'United Airlines', 'icao': 'UAL'}
        ]
        
        airports = [
            {'iata': 'SIN', 'name': 'Singapore Changi Airport', 'city': 'Singapore'},
            {'iata': 'LHR', 'name': 'London Heathrow Airport', 'city': 'London'},
            {'iata': 'NRT', 'name': 'Narita International Airport', 'city': 'Tokyo'},
            {'iata': 'DXB', 'name': 'Dubai International Airport', 'city': 'Dubai'},
            {'iata': 'SYD', 'name': 'Sydney Kingsford Smith Airport', 'city': 'Sydney'},
            {'iata': 'BKK', 'name': 'Suvarnabhumi Airport', 'city': 'Bangkok'},
            {'iata': 'HKG', 'name': 'Hong Kong International Airport', 'city': 'Hong Kong'},
            {'iata': 'JFK', 'name': 'John F. Kennedy International Airport', 'city': 'New York'}
        ]
        
        aircraft_types = [
            'A350-900', 'A380-800', 'B777-300ER', 'B787-9', 'A320-200', 'B737-800', 'A330-300', 'B747-400'
        ]
        
        statuses = ['scheduled', 'active', 'landed', 'cancelled', 'incident', 'diverted']
        
        flights = []
        
        for i in range(limit):
            # Filter by airline if specified
            if airline_iata:
                airline_options = [a for a in airlines if a['iata'] == airline_iata]
                if not airline_options:
                    continue
                airline = airline_options[0]
            else:
                airline = random.choice(airlines)
            
            departure_airport = random.choice(airports)
            arrival_airport = random.choice([a for a in airports if a['iata'] != departure_airport['iata']])
            
            # Generate flight times
            base_time = datetime.now()
            departure_time = base_time + timedelta(hours=random.randint(-12, 24))
            flight_duration = timedelta(hours=random.randint(1, 16), minutes=random.randint(0, 59))
            arrival_time = departure_time + flight_duration
            
            flight_number = f"{airline['iata']}{random.randint(100, 9999)}"
            
            flight = {
                'flight_date': departure_time.strftime('%Y-%m-%d'),
                'flight_status': random.choice(statuses),
                'departure': {
                    'airport': departure_airport['name'],
                    'timezone': 'UTC',
                    'iata': departure_airport['iata'],
                    'icao': f"K{departure_airport['iata']}",
                    'terminal': str(random.randint(1, 4)),
                    'gate': f"{random.choice(['A', 'B', 'C'])}{random.randint(1, 30)}",
                    'delay': random.randint(0, 60) if random.random() > 0.7 else None,
                    'scheduled': departure_time.isoformat(),
                    'estimated': departure_time.isoformat(),
                    'actual': departure_time.isoformat() if random.random() > 0.3 else None
                },
                'arrival': {
                    'airport': arrival_airport['name'],
                    'timezone': 'UTC',
                    'iata': arrival_airport['iata'],
                    'icao': f"K{arrival_airport['iata']}",
                    'terminal': str(random.randint(1, 4)),
                    'gate': f"{random.choice(['A', 'B', 'C'])}{random.randint(1, 30)}",
                    'baggage': str(random.randint(1, 20)),
                    'delay': random.randint(0, 60) if random.random() > 0.7 else None,
                    'scheduled': arrival_time.isoformat(),
                    'estimated': arrival_time.isoformat(),
                    'actual': arrival_time.isoformat() if random.random() > 0.5 else None
                },
                'airline': {
                    'name': airline['name'],
                    'iata': airline['iata'],
                    'icao': airline['icao']
                },
                'flight': {
                    'number': flight_number,
                    'iata': flight_number,
                    'icao': f"{airline['icao']}{flight_number[2:]}"
                },
                'aircraft': {
                    'registration': f"9V-{random.choice(['A', 'B', 'S'])}{random.choice(['A', 'B', 'C'])}{random.choice(['A', 'B', 'C'])}",
                    'iata': random.choice(aircraft_types).split('-')[0],
                    'icao': random.choice(aircraft_types).replace('-', ''),
                    'icao24': f"{random.randint(100000, 999999):06x}"
                },
                'live': {
                    'updated': datetime.now().isoformat(),
                    'latitude': round(random.uniform(-90, 90), 6),
                    'longitude': round(random.uniform(-180, 180), 6),
                    'altitude': random.randint(0, 45000),
                    'direction': random.randint(0, 360),
                    'speed_horizontal': random.randint(0, 900),
                    'speed_vertical': random.randint(-50, 50),
                    'is_ground': random.random() > 0.7
                } if random.random() > 0.3 else None
            }
            
            flights.append(flight)
        
        return {
            'success': True,
            'data': flights,
            'pagination': {
                'limit': limit,
                'offset': 0,
                'count': len(flights),
                'total': len(flights)
            },
            'source': 'simulation'
        }
    
    def _get_simulated_flight_by_number(self, flight_number):
        """Get simulated flight data for a specific flight number"""
        flights_data = self._get_simulated_flights(limit=1)
        if flights_data['data']:
            flight = flights_data['data'][0]
            flight['flight']['number'] = flight_number
            flight['flight']['iata'] = flight_number
            return {
                'success': True,
                'data': flight,
                'source': 'simulation'
            }
        
        return {
            'success': False,
            'data': None,
            'error': 'Flight not found',
            'source': 'simulation'
        }
    
    def _get_simulated_airport_flights(self, airport_iata, flight_type, limit):
        """Get simulated flights for a specific airport"""
        flights_data = self._get_simulated_flights(limit=limit)
        
        # Filter flights by airport
        filtered_flights = []
        for flight in flights_data['data']:
            if flight_type == 'departure' and flight['departure']['iata'] == airport_iata:
                filtered_flights.append(flight)
            elif flight_type == 'arrival' and flight['arrival']['iata'] == airport_iata:
                filtered_flights.append(flight)
        
        return {
            'success': True,
            'data': filtered_flights,
            'pagination': {
                'limit': limit,
                'offset': 0,
                'count': len(filtered_flights),
                'total': len(filtered_flights)
            },
            'source': 'simulation'
        }
    
    def get_api_status(self):
        """Get API status and configuration"""
        return {
            'api_key_configured': bool(self.api_key),
            'using_simulation': self.use_simulation,
            'base_url': self.base_url,
            'status': 'active' if self.api_key else 'simulation_mode'
        }

# Global flight tracker instance
flight_tracker = FlightTracker()

