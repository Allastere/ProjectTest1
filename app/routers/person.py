from fastapi import FastAPI, Body, Response, status, HTTPException, Depends, APIRouter
from ..database import get_db
from sqlalchemy.orm import Session
from .. import schemas, models, utils

router = APIRouter(prefix="/persons", tags=["Persons"])




@router.post("/", status_code= status.HTTP_201_CREATED, response_model= schemas.Person)
def create_user(user: schemas.PersonCreate, db: Session = Depends(get_db)):
    user.password = utils.hash(user.password) ### I shortened the code
    new_user = models.Person(**user.model_dump()) ### I'm not sure that it works correctly because the color is different
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/{id}", response_model= schemas.Person)
def receive_user(id: int, db : Session = Depends(get_db)):
    user = db.query(models.Person).filter(id == models.Person.id).first() ### Maybe models.Person.id == id
    if not user:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= f"User with id {id} doesn't exist")
    return user