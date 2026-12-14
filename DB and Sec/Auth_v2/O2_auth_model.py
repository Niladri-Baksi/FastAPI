#defining the table

from O1_auth_database import Base
from sqlalchemy import Column, Integer, String, VARCHAR, Date

class User(Base):
    __tablename__="Users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True)
    email = Column(String(70), unique=True, index=True)
    hashedPassword = Column(String(250)) #password should be hashed before storing in dB
    role = Column(String(50), default="user")