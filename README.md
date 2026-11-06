Vehicle Tracking System

Overview
This project is a FastAPI-based vehicle tracking application for managing GPS-enabled devices, user authentication, live tracking, and AI-powered vehicle query answering. It is designed for a fleet of ESP32-based trackers that send GPS data to the backend, while users can view routes and ask questions about the vehicle's movement history.

Core features
- User registration and JWT-based authentication
- Role-based access for admin and user accounts
- ESP32 device provisioning and hardware authentication
- GPS data ingestion from tracked vehicles
- Real-time live updates over WebSocket
- Daily tracking history queries for each device
- Background GPS processing with APScheduler
- ChromaDB vector storage for GPS history chunks
- AI-based GPS Q&A using Ollama and retrieval-augmented generation
- Reverse geocoding to turn coordinates into readable location names

Technology stack
- Python 3.11+
- FastAPI
- SQLAlchemy
- MySQL
- PyJWT and BCrypt for auth
- APScheduler for background jobs
- ChromaDB for vector search
- Ollama / LangChain-based LLM integration
- WebSockets for live tracking updates
- Geopy for reverse geocoding

Project structure
- main.py: FastAPI application startup and router registration
- database.py: database configuration and SQLAlchemy setup
- security/: user registration, auth, JWT, role checks
- esp/: ESP32 device models, routes, and authentication logic
- gps/: scheduling, GPS data processing, and vector indexing
- llm/: GPS RAG logic and AI question answering
- ui/: WebSocket routes for frontend live tracking
- vectordb/: local vector database storage

Environment configuration
Create a .env file in the project root with variables like:
- DB_PASSWORD
- DB_USER
- DB_HOST
- DB_PORT
- DB_NAME
- SECRET_KEY

The application reads these values using pydantic-settings.

Installation
1. Open a terminal in the project folder.
2. Create a virtual environment:
   python -m venv .venv
3. Activate the environment:
   .venv\Scripts\activate
4. Install dependencies:
   pip install -r requirements.txt
5. Make sure MySQL is running and a database named tracking_db exists.
6. Ensure Ollama is installed and running if you want the AI question answering feature to work.

Run the application
Start the API server with:
uvicorn main:app --reload

The app will start on:
http://127.0.0.1:8000

Main API endpoints
- POST /register: register a new user
- POST /token: login and receive an access token
- GET /admin/dashboard: admin-only dashboard
- GET /user/dashboard: user dashboard
- POST /device/provision: register and generate a device key for an ESP32
- POST /device/track: receive GPS location data from the device
- POST /device/claim: link a device to a user
- GET /device/user-devices: list user devices
- GET /device/history/{mac_address}/today: fetch today's GPS history
- POST /gps/ask: ask a natural-language question about vehicle movement
- WS /ws/track/{mac_address}: live tracking WebSocket endpoint

Example workflow
1. Register a user.
2. Login to get a JWT bearer token.
3. Provision a device using the fleet secret and MAC address.
4. Claim the device to the logged-in user.
5. Send GPS data from the ESP32 to /device/track.
6. Use the dashboard or /gps/ask to query historical movement and get AI summaries.

Notes
- The scheduler automatically processes active devices every 10 seconds.
- GPS records are converted into chunks and indexed into ChromaDB for semantic retrieval.
- The app is designed to support a real-time fleet tracking dashboard in the frontend.
- For production use, move secrets to a secure environment and harden API validation.

License
This project does not include a license file. Please add a license if you plan to distribute it publicly.
