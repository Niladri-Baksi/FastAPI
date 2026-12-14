#hash and verify password

from passlib.context import CryptContext
from O2_auth_model import User
'''
- passlib is a Python library for password hashing.
- CryptContext helps us manage password hashing and verification.
- It supports different hashing algorithms.
'''

pwd_context=CryptContext(schemes=["argon2"],deprecated="auto") 
'''
schemes=["argon2"]: Tells Passlib to use the Argon2 hashing algorithm. 
deprecated="auto": Automatically identifies outdated hashing schemes when verifying passwords.
'''

def hash_password(password:str) -> str:
    return pwd_context.hash(password)
'''
- password: str → Takes a password as input.
- pwd_context.hash(password) → Converts the original password into a secure hash.
- -> str → Returns the hashed password as a string.
You store this hashed password in your database, NOT the original password.
'''

def verify_password(plain_password:str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
'''
plain_password  :  Password entered by the user
hashed_password  :  Previously stored password hash in dB
1. Reads the salt and hashing configuration stored inside the existing hash.
2. Hashes the newly entered password using that same salt and configuration.
3. Checks whether the resulting hash matches the stored hash.
4. Returns True or False.
It doesn't simply hash the entered password again and compare strings. Password hashing uses random salts, so the resulting hashes can differ. verify() handles the comparison correctly.
'''