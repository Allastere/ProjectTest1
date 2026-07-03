from fastapi import FastAPI
from . import models
from .database import engine
from .routers import auth, person, post

app = FastAPI()

#models.Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "Hello World"}

app.include_router(auth.router) 
app.include_router(person.router)
app.include_router(post.router)