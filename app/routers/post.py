from typing import List
from fastapi import Depends, HTTPException, status, APIRouter, Response
from .. import schemas, utils, models, oauth2
from ..database import get_db
from sqlalchemy.orm import Session
import logging



router = APIRouter(prefix="/posts", tags=["Posts"])

logger = logging.getLogger("uvicorn.error")

@router.get("/", response_model= List[schemas.PostOut])
def get_posts(db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    results = db.query(models.Post).filter(models.Post.owner_id == current_user.id)
    return results


@router.get("/{id}", response_model = schemas.PostOut)
def get_post(id: int, db: Session= Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if not post:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail=f"The post with id = {id} doesn't exist")
    if post.owner_id != current_user.id: ### Maybe without .id
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"This post doesn't belong to you")
    return post ### Maybe orm_to_dict(post)
    
@router.post("/", status_code= status.HTTP_201_CREATED ,response_model= schemas.Post)
def create_post(post: schemas.PostCreate, current_user: int = Depends(oauth2.get_current_user), db: Session = Depends(get_db)):
    new_post = models.Post(owner_id = current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.put("/{id}", response_model = schemas.Post)
def change_post(id: int, updated_post: schemas.PostCreate, current_user: int = Depends(oauth2.get_current_user), db: Session = Depends(get_db)):
    changed_post = db.query(models.Post).filter(models.Post.id == id)
    post = changed_post.first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"The post with id = {id} doesn't exist")
    if post.owner_id != current_user.id: ### Maybe without .id
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"This post doesn't belong to you")
    
    changed_post.update(updated_post.model_dump(), synchronize_session=False)
    db.commit()
    return changed_post.first()

@router.delete("/{id}", status_code= status.HTTP_204_NO_CONTENT)
def post_delete(id: int, current_user: int = Depends(oauth2.get_current_user), db : Session = Depends(get_db)):
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"The post with id = {id} doesn't exist")
    if post.owner_id != current_user.id: ### Maybe without .id
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"This post doesn't belong to you")
    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)