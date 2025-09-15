# Phone Number Search Tool

A comprehensive tool for searching caller ID, carrier information, and associated user data for phone numbers.

## Features

- **Phone Number Validation**: Validates and formats phone numbers using the `phonenumbers` library
- **Carrier Detection**: Identifies the carrier and carrier type for phone numbers
- **Geographic Information**: Provides region and country information
- **User Association**: Links phone numbers to user profiles with contact information
- **Database Storage**: SQLite database for persistent storage of phone numbers and user data
- **Web Interface**: Clean, responsive web interface for easy searching
- **REST API**: JSON API endpoints for programmatic access

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd AllSearch
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional):
   ```bash
   cp env.example .env
   # Edit .env with your API keys if you have them
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** and go to `http://localhost:5000`

## Usage

### Web Interface

1. Enter a phone number in the search box (e.g., +1234567890)
2. Click "Search" to get carrier and user information
3. View detailed results including carrier name, type, region, and associated user data

### API Endpoints

#### Search Phone Number
```bash
POST /api/search
Content-Type: application/json

{
  "phone_number": "+1234567890"
}
```

#### Add User
```bash
POST /api/add_user
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "address": "123 Main St",
  "notes": "Customer since 2020"
}
```

#### Link User to Phone Number
```bash
POST /api/link_user
Content-Type: application/json

{
  "phone_id": 1,
  "user_id": 1
}
```

#### Get All Users
```bash
GET /api/users
```

## Database Schema

### PhoneNumber Table
- `id`: Primary key
- `number`: Original phone number
- `formatted_number`: E.164 formatted number
- `country_code`: Country code
- `national_number`: National number
- `carrier_name`: Carrier name
- `carrier_type`: Type of carrier (mobile, landline, etc.)
- `region`: Geographic region
- `is_valid`: Whether the number is valid
- `user_id`: Foreign key to User table

### User Table
- `id`: Primary key
- `name`: User's name
- `email`: Email address
- `address`: Physical address
- `notes`: Additional notes

### Carrier Table
- `id`: Primary key
- `name`: Carrier name
- `country_code`: Country code
- `carrier_type`: Type of carrier
- `mcc`: Mobile Country Code
- `mnc`: Mobile Network Code

## Configuration

### Environment Variables

- `DATABASE_URL`: Database connection string (default: sqlite:///phone_search.db)
- `TWILIO_API_KEY`: Twilio API key for enhanced carrier detection
- `NUMVERIFY_API_KEY`: NumVerify API key for additional validation

### Optional Enhancements

1. **External API Integration**: Add support for external APIs like Twilio or NumVerify for enhanced carrier detection
2. **Bulk Import**: Add functionality to import phone numbers from CSV files
3. **Export Features**: Add ability to export search results
4. **Authentication**: Add user authentication and authorization
5. **Rate Limiting**: Implement rate limiting for API endpoints

## Dependencies

- **Flask**: Web framework
- **Flask-SQLAlchemy**: Database ORM
- **phonenumbers**: Phone number parsing and validation
- **requests**: HTTP library for external API calls
- **python-dotenv**: Environment variable management

## License

This project is open source and available under the MIT License.
