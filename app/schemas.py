from pydantic import BaseModel, EmailStr
from typing import Optional

class PersonBase(BaseModel):
    name: str
    age: int 
    email: str

class PersonCreate(PersonBase):
    password: str

class Person(PersonBase):
    id: int
    model_config = {"from_attributes": True} 

class PostBase(BaseModel):
    title: str
    content: str
    owner_id: int
    
class Owner(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}

class PostOut(PostBase):
    id: int
    owner: Owner
    model_config = {"from_attributes": True}

class PostCreate(BaseModel):
    title: str
    content: str

class Post(PostBase):
    id: int
    owner_id: int
    model_config = {"from_attributes": True}

class UserLogin(BaseModel): ### It's no longer needed 
    email: EmailStr
    password: str

class Token(BaseModel): ### It's needed in login in post
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[str] = None