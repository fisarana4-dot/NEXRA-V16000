from fastapi import FastAPI
from app.api.v1.endpoints.gateway import status, capabilities
app=FastAPI()
app.get("/")(status)
app.get("/capabilities")(capabilities)
