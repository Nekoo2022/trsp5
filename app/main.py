import os

from fastapi import FastAPI

from app.routers import admin, chat, rooms, tasks, users

app = FastAPI(title="Task API")
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(chat.router)
app.include_router(rooms.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
