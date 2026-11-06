from fastapi import FastAPI
from database import engine
from esp.routes import device_route
from gps.schedular.gps_schedular import start_scheduler, stop_scheduler
from routers import llm_route
from security.models.security_model import Base
from security.routes.security_route import router as security_router
from ui.routes import websocket_route
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Startup
    start_scheduler()

    yield

    # Shutdown
    stop_scheduler()


app = FastAPI(title="IOT Tracking Vehicle with Auth API",lifespan=lifespan)

#Allow your Vue frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173","https://anugrahb.xyz","https://back.anugrahb.xyz"], # Add your Vue app's URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(security_router)
app.include_router(device_route.router)
app.include_router(websocket_route.router)
app.include_router(llm_route.router)

# Create all tables in the database
Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "API is running"}



