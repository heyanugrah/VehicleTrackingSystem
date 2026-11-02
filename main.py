from fastapi import FastAPI
from routes.security_route import router as security_router


app = FastAPI(title="IOT Tracking Vehicle with Auth API")
app.include_router(security_router)

@app.get("/")
def read_root():
    return {"message": "API is running"}