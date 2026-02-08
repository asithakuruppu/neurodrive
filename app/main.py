from fastapi import FastAPI
from app.api.v1.api import api_router
from app.db.db import get_db, engine, Base


app = FastAPI(
   title="nuerodrive",
    version="1.0.0",
    description="A REST API for managing student course enrollments",
)

Base.metadata.create_all(bind=engine)

app.include_router(api_router, prefix="/api/v1")
