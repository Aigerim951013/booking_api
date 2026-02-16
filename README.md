# Booking API (Django + DRF)

## Features
- Rooms model: name, capacity, has_projector
- Bookings model: room, user_name, start_time, end_time, created_at
- Business rules in serializer:
  - end_time must be greater than start_time
  - no overlap bookings for the same room
  - max 3 active bookings for one user
  - booking create in transaction.atomic()
  - warning log if booking created < 10 minutes before start_time

## Endpoints
- GET /rooms/ - list rooms
- GET /rooms/<id>/bookings/ - list bookings for room
- POST /bookings/ - create booking
- GET /rooms/free/?start_time=<datetime>&end_time=<datetime> - list free rooms

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver


