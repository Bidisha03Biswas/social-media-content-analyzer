# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload

app = FastAPI(title="Social Media Content Analyzer")

# --- CORS Middleware (for frontend connection) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Include API routes ---
app.include_router(upload.router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Welcome to the Social Media Content Analyzer API!"}
