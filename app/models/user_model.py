from sqlalchemy import Column, Integer, String
import uuid
from app.core.database import Base
class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True,default=lambda: str(uuid.uuid4()))

    username = Column(String, unique=True, nullable=False)

    email = Column(String, unique=True, nullable=False)

    password = Column(String, nullable=False)   
