from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import phonenumbers
from phonenumbers import carrier, geocoder
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///phone_search.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class PhoneNumber(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(20), unique=True, nullable=False)
    formatted_number = db.Column(db.String(20), nullable=False)
    country_code = db.Column(db.String(5), nullable=False)
    national_number = db.Column(db.String(15), nullable=False)
    carrier_name = db.Column(db.String(100))
    carrier_type = db.Column(db.String(50))
    region = db.Column(db.String(100))
    timezone = db.Column(db.String(50))
    is_valid = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # Relationship to user
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    user = db.relationship('User', backref='phone_numbers')

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    address = db.Column(db.Text, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class Carrier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    country_code = db.Column(db.String(5), nullable=False)
    carrier_type = db.Column(db.String(50), nullable=False)
    mcc = db.Column(db.String(10), nullable=True)  # Mobile Country Code
    mnc = db.Column(db.String(10), nullable=True)  # Mobile Network Code

class PhoneSearchService:
    def __init__(self):
        self.carrier_apis = {
            'twilio': os.getenv('TWILIO_API_KEY'),
            'numverify': os.getenv('NUMVERIFY_API_KEY'),
        }
    
    def parse_phone_number(self, phone_number):
        """Parse and validate phone number"""
        try:
            # Parse the phone number
            parsed_number = phonenumbers.parse(phone_number, None)
            
            if not phonenumbers.is_valid_number(parsed_number):
                return None, "Invalid phone number"
            
            # Extract information
            country_code = str(parsed_number.country_code)
            national_number = str(parsed_number.national_number)
            formatted_number = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
            
            return {
                'formatted_number': formatted_number,
                'country_code': country_code,
                'national_number': national_number,
                'parsed_number': parsed_number
            }, None
            
        except phonenumbers.NumberParseException as e:
            return None, f"Error parsing number: {str(e)}"
    
    def get_carrier_info(self, parsed_number):
        """Get carrier information using phonenumbers library"""
        try:
            carrier_name = carrier.name_for_number(parsed_number, "en")
            carrier_type = carrier.type_for_number(parsed_number, "en")
            region = geocoder.description_for_number(parsed_number, "en")
            
            return {
                'carrier_name': carrier_name,
                'carrier_type': carrier_type,
                'region': region
            }
        except Exception as e:
            return {
                'carrier_name': 'Unknown',
                'carrier_type': 'Unknown',
                'region': 'Unknown'
            }
    
    def search_phone_number(self, phone_number):
        """Main search function"""
        # Parse the phone number
        parsed_data, error = self.parse_phone_number(phone_number)
        if error:
            return None, error
        
        # Get carrier information
        carrier_info = self.get_carrier_info(parsed_data['parsed_number'])
        
        # Check if number exists in database
        existing_number = PhoneNumber.query.filter_by(number=phone_number).first()
        
        if existing_number:
            # Update existing record
            existing_number.carrier_name = carrier_info['carrier_name']
            existing_number.carrier_type = carrier_info['carrier_type']
            existing_number.region = carrier_info['region']
            db.session.commit()
            phone_record = existing_number
        else:
            # Create new record
            phone_record = PhoneNumber(
                number=phone_number,
                formatted_number=parsed_data['formatted_number'],
                country_code=parsed_data['country_code'],
                national_number=parsed_data['national_number'],
                carrier_name=carrier_info['carrier_name'],
                carrier_type=carrier_info['carrier_type'],
                region=carrier_info['region']
            )
            db.session.add(phone_record)
            db.session.commit()
        
        return phone_record, None

# Initialize search service
search_service = PhoneSearchService()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_phone():
    data = request.get_json()
    phone_number = data.get('phone_number')
    
    if not phone_number:
        return jsonify({'error': 'Phone number is required'}), 400
    
    phone_record, error = search_service.search_phone_number(phone_number)
    
    if error:
        return jsonify({'error': error}), 400
    
    # Get associated user if exists
    user_data = None
    if phone_record.user:
        user_data = {
            'id': phone_record.user.id,
            'name': phone_record.user.name,
            'email': phone_record.user.email,
            'address': phone_record.user.address,
            'notes': phone_record.user.notes
        }
    
    result = {
        'phone_number': {
            'id': phone_record.id,
            'number': phone_record.number,
            'formatted_number': phone_record.formatted_number,
            'country_code': phone_record.country_code,
            'national_number': phone_record.national_number,
            'carrier_name': phone_record.carrier_name,
            'carrier_type': phone_record.carrier_type,
            'region': phone_record.region,
            'is_valid': phone_record.is_valid,
            'created_at': phone_record.created_at.isoformat()
        },
        'user': user_data
    }
    
    return jsonify(result)

@app.route('/api/add_user', methods=['POST'])
def add_user():
    data = request.get_json()
    
    user = User(
        name=data.get('name'),
        email=data.get('email'),
        address=data.get('address'),
        notes=data.get('notes')
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'address': user.address,
        'notes': user.notes
    })

@app.route('/api/link_user', methods=['POST'])
def link_user():
    data = request.get_json()
    phone_id = data.get('phone_id')
    user_id = data.get('user_id')
    
    phone_record = PhoneNumber.query.get(phone_id)
    user_record = User.query.get(user_id)
    
    if not phone_record or not user_record:
        return jsonify({'error': 'Phone number or user not found'}), 404
    
    phone_record.user_id = user_id
    db.session.commit()
    
    return jsonify({'message': 'User linked successfully'})

@app.route('/api/users')
def get_users():
    users = User.query.all()
    return jsonify([{
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'address': user.address,
        'notes': user.notes
    } for user in users])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
