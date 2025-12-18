from fastapi import FastAPI
from .routes import router

app = FastAPI(title="Phone Validator API")
app.include_router(router)
