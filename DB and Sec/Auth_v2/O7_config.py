from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import O2_auth_model,O4_schemas,O5_utils
from O1_auth_database import get_db, engine
from O3_auth_createTable import create_tables
from jose import jwt
from datetime import datetime,timedelta

import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

#Helper fn that creates a JWT access token after a user successfully logs in
'''
-Defines a function called create_access_token...data: dict means it accepts a Python dictionary.
-Creates a copy of the dictionary to add more information to this dictionary before converting it into a JWT.
-Calculates when the JWT token should expire.
    - datetime.utcnow() → Gets the current UTC date and time.
    - timedelta(minutes=...) → Represents a duration in minutes.
    - + → Adds that duration to the current time.
-to_encode.update({})---Adds the expiration time to our dictionary...exp is a standard JWT claim that tells the server when the token expires
-encode_jwt=jwt.encode()
    - to_encode contains the user's information.
    - SECRET_KEY helps ensure the token hasn't been tampered with.
    - ALGORITHM specifies the signing method.
-The function returns an encoded JWT string.

'''
def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.utcnow()+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encode_jwt=jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encode_jwt

'''
A JWT generally has three parts:
Header  Payload  Signature-----Separated by dots (.)
xxxxx.yyyyy.zzzzz
- Header: Contains the signing algorithm.
- Payload: Contains information such as the user ID and expiry time.
- Signature: Helps verify that the token hasn't been modified.
'''

