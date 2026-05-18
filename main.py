import os
import sys
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import invoice

# Setup basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Verify API key
if not os.getenv("XAI_API_KEY"):
    logger.error("CRITICAL: XAI_API_KEY is not set in environment variables.")
    sys.exit(1)

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Elimai Expense AI", version="1.0.0")

# Enable CORS for all origins (for testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(invoice.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}
