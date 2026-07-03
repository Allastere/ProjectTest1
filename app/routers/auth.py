from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from .. import database, schemas, models, utils, oauth2
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

router = APIRouter(tags=['Authentication'])

@router.post("/login", response_model = schemas.Token)
def login(user_credential: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.Person).filter(models.Person.email == user_credential.username).first()
    if not user:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= f"The user with email = {user_credential.email} doesn't exist")
    if not utils.verify(user_credential.password, user.password):
        raise HTTPException(status_code= status.HTTP_403_FORBIDDEN, detail= f"Invalid credentials")
    access_token = oauth2.create_access_token(data= {"user_id": user.id})
    return{"access_token": access_token, "token_type": "bearer"}

