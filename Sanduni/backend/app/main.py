"""Assemble the AgentPay API, middleware, and application lifecycle."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import agent_identity, agent_telemetry
from .config import required_secret
from .database import SessionLocal, initialize_database
from .demo_data import seed
from .routers import audit, bank, merchant, shopping, wallet
from .transport import install_transport


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Check the admin token, prepare the database, and run telemetry until shutdown."""
    required_secret("ADMIN_TOKEN")
    agent_identity.warn_if_incomplete()
    initialize_database()
    with SessionLocal() as db:
        seed(db)
        db.commit()
    agent_telemetry.configure()
    try:
        yield
    finally:
        agent_telemetry.shutdown()


app = FastAPI(title="AgentPay Nexus API", version="0.1.0", lifespan=lifespan)
install_transport(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Trace-Id"],
)


@app.get("/api")
def api_root():
    """Return the API name, version, and demo mode for the root health check."""
    return {"name": "AgentPay Nexus", "version": "0.1.0", "mode": "mock-data reference implementation"}


app.include_router(shopping.router)
app.include_router(merchant.router)
app.include_router(wallet.router)
app.include_router(bank.router)
app.include_router(audit.router)
