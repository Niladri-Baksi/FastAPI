#mention all pydantic models

from pydantic import BaseModel, EmailStr

#schema for creating new user
class NewUser(BaseModel):
    username:str
    email:EmailStr
    password:str
    # role:str = "user" #users shouldn't assign any roles to themselves to prevent assigning themselves an admin role

#schema for user login
class UserLogin(BaseModel):
    username:str
    password:str

#users updates own credentials
class UpdateUser(BaseModel):
    username: str
    email: str
    password: str

#admin updates users credentials
class AdminUpdateUser(BaseModel):
    username: str
    email: str
    password: str
    role: str