from sqlalchemy import Boolean, Column, Integer, String, ForeignKey
from database import Base

class  DBUser(Base):
    __tablename__ = "registered_users"
    __table_args__ = {'extend_existing': True} #reuse the sametable

    id = Column(Integer, primary_key=True, index=True)
    # Add a length of 50 for username and email
    username = Column(String(50), unique=True, index=True)
    email = Column(String(50), unique=True, index=True)
    # Add a length of 255 for the hashed password
    hashed_password = Column(String(255))
    role = Column(String(50), default="user")
    disabled = Column(Boolean, default=False)