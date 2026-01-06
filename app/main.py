from fastapi import FastAPI
from app.database import db
from app.routes import router

app = FastAPI(title="HTTP Metadata Inventory Service")

@app.on_event("startup")
async def startup_db_client():
    db.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    db.close()

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Service is running"}
