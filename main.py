import database
from fastapi import FastAPI
from routes import router as contacts_router

database.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="Contacts REST API",
    description="REST API для управління контактами",
    version="1.0.0",
)

app.include_router(contacts_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Contacts REST API. Visit /docs for Swagger UI."
    }
