from fastapi import FastAPI
from database import engine
from esp.routes import device_route
from security.models.security_model import Base
from security.routes.security_route import router as security_router
from ui.routes import websocket_route
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="IOT Tracking Vehicle with Auth API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Your Vue server URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(security_router)
app.include_router(device_route.router)
app.include_router(websocket_route.router)

# Create all tables in the database
Base.metadata.create_all(bind=engine)

@app.get("/")
def read_root():
    return {"message": "API is running"}