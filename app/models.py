from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship 

class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key = True)
    name = Column(String, nullable = False)
    age = Column(Integer, nullable=False)
    email = Column(String, unique = True, nullable = False)
    password = Column(String, nullable = False)
    posts = relationship("Post", back_populates="owner", cascade="all, delete-orphan")

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable= False)
    content = Column(String)
    owner_id = Column(Integer, ForeignKey("persons.id", ondelete= "CASCADE"), nullable=False)
    owner = relationship("Person", back_populates="posts", lazy="joined")
