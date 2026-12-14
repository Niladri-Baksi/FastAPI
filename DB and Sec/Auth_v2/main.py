from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import O2_auth_model,O4_schemas,O5_utils
from O1_auth_database import get_db, engine
from O3_auth_createTable import create_tables
from O7_config import create_access_token
from jose import jwt
from pydantic import BaseModel
from datetime import datetime,timedelta
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError
from contextlib import asynccontextmanager
from sqlalchemy import or_
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))



# Handles application startup and shutdown events, creating database tables on startup if missing.
@asynccontextmanager
async def lifespan(app : FastAPI):
    #initialize db at start
    create_tables()
    yield #Everything before yield executes during application startup.Everything after yield executes during application shutdown.

app=FastAPI(lifespan=lifespan)

# app=FastAPI()

@app.get("/health")
def health():
    return {"status": "Running"}

'''
- Depends() is FastAPI's dependency injection mechanism.
- It tells FastAPI to execute get_db() and provide its yielded database session.
- That session is received through the variable db.
'''
@app.post("/signup")
def register_user(user: O4_schemas.NewUser, db: Session=Depends(get_db)):
    #check if user exists
    existing_user=db.query(O2_auth_model.User).filter(O2_auth_model.User.username==user.username).first() #This SQLAlchemy query searches the database for a user whose username matches user.username and returns the first matching complete user record.
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    #hash password
    hashed_password=O5_utils.hash_password(user.password)

    #create new user instance
    new_user=O2_auth_model.User(
        username=user.username,
        email=user.email,
        hashedPassword=hashed_password,
        role=user.role
    )

    #save user to dB
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    #return the value(excluding password)
    return{'id':new_user.id, 'username':new_user.username, 'email':new_user.email, 'role':new_user.role}

'''
OAuth2PasswordRequestForm in FastAPI is used to receive login credentials (username and password) from a client through a form.
- It extracts the username and password fields from the request.
- Makes them available to your login endpoint.
- Commonly used in OAuth2 password-based authentication to authenticate users and generate an access token (JWT).
It handles receiving login credentials in the format expected by OAuth2, so you don't have to manually extract them from the request.

- OAuth2PasswordRequestForm is a dependency class, not a normal Pydantic request model.
- Depends() tells FastAPI to create an instance of this class and extract the username and password from the incoming form data.
- Without Depends(), FastAPI tries to treat it as a regular request field, resulting in the error.
'''

@app.post("/login")
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # existing_user=db.query(O2_auth_model.User).filter(O2_auth_model.User.username==form_data.username).first() #checks for only username
    existing_user = db.query(O2_auth_model.User).filter(or_(O2_auth_model.User.username == form_data.username,O2_auth_model.User.email == form_data.username)).first() #checks for username or email i.e can login with either username or email
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Username")
    if not O5_utils.verify_password(form_data.password, existing_user.hashedPassword):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Password")

    token_data={'sub':existing_user.username,'role':existing_user.role}
    token=create_access_token(token_data)
    return {"access_token":token, "token_type":"bearer"}

'''
JWT authentication + Role-Based Access Control (RBAC) in FastAPI:

- First, it checks whether the user is logged in.
- Then, it checks what role the user has.
- Finally, it decides whether that role is allowed to access a particular endpoint.
'''

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login") #oauth2_scheme: Tells FastAPI to expect a Bearer token in the request's Authorization header. tokenUrl="login" tells Swagger UI where users can obtain their token.
'''
get_current_user() identifies the currently logged-in user.

Step 1: Depends(oauth2_scheme) extracts the JWT token from the request.

Step 2: Decode the token:
payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
- Decodes the JWT using the secret key.
- Retrieves the information stored inside the token.

Step 3: Extract username and role

Step 4: Check credentials:
If either value is missing, authentication fails.
The except JWTError block also rejects invalid or expired tokens.

Step 5: Return user details
'''

def get_current_user(token:str=Depends(oauth2_scheme)):
    credential_exception=HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="couldn't verify credentials", headers={"WWW-Authenticate":"Bearer"})
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
        username:str = payload.get("sub")
        role:str = payload.get("role")
        if username is None or role is None:
            raise credential_exception

    except JWTError:
        raise credential_exception

    return {"username":username, "role":role}


'''
Protected Route: Only authenticated users can access this endpoint.
- Requires a valid JWT token.
- get_current_user() verifies the token.
- If valid, the user's details are passed into current_user.
'''

@app.get("/protected")
def protected_route(current_user:dict=Depends(get_current_user)):
    return {"Message":f"Hello, {current_user['username']} | You have accessed a protected route"}

'''
required_roles() accepts a list of roles that are allowed to access a particular endpoint.

role_checker() first authenticates the user and retrieves their role.
'''

def required_roles(allowed_roles:list[str]):
    def role_checker(current_user:dict=Depends(get_current_user)):
        user_role=current_user.get("role")
        if user_role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Not enough permission")

        return current_user
    return role_checker

'''
get_current_user() handles authentication, while required_roles() handles authorization.

JWT Authentication + Role-Based Access Control (RBAC) Pipeline
1. OAuth2PasswordBearer → Extracts JWT token from the request's Authorization header.
2. get_current_user() → Decodes and verifies JWT using the secret key; extracts username and role from the payload.
3. protected_route() → Uses Depends(get_current_user) to allow only authenticated users.
4. require_roles(allowed_roles) → Accepts a list of roles permitted to access an endpoint.
5. role_checker() → Gets the current user's role and checks whether it exists in allowed_roles.

Match → Access granted.
No match → 403 Forbidden.

Overall Flow
Valid token + permitted role = Access granted
Client Request → OAuth2PasswordBearer → get_current_user() → Token Verification → Extract User & Role → role_checker() → Check Allowed Roles → Protected Endpoint

HTTP status codes:
401 → Invalid/missing token (authentication failure).
403 → Valid token but insufficient permissions (authorization failure).
'''
#endpoint to get the welcome admin message
@app.get("/admin")
def admin_route(current_user: dict = Depends(required_roles(["admin"]))):
    return {"message": "Welcome Admin!"}

#endpoint for any users to update their own details except their own roles
@app.put("/users/update")
def update_user(user: O4_schemas.UpdateUser, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    updated_user = db.query(O2_auth_model.User).filter(O2_auth_model.User.username == current_user["username"]).first()

    if updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    updated_user.username = user.username
    updated_user.email = user.email
    updated_user.hashedPassword = O5_utils.pwd_context.hash(user.password)
    #updated_user.hashedPassword = O5_utils.hash_password(user.password)

    db.commit()
    db.refresh(updated_user)

    return {"message": "Credentials updated successfully by user"}

#endpoint for admin to update any credentials of any users in the dB
@app.put("/admin/update-user/{user_id}")
def admin_update_user(user_id: int, user: O4_schemas.AdminUpdateUser, db: Session = Depends(get_db), current_user: dict = Depends(required_roles(["admin"]))):
    admin_updated_user = db.query(O2_auth_model.User).filter(O2_auth_model.User.id == user_id).first()

    if admin_updated_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    admin_updated_user.username = user.username
    admin_updated_user.email = user.email
    admin_updated_user.hashedPassword = O5_utils.hash_password(user.password)
    admin_updated_user.role = user.role

    db.commit()
    db.refresh(admin_updated_user)

    return {"message": f"User credentials updated successfully by admin {current_user['username']}"}


@app.delete("/admin/delete-user/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: dict = Depends(required_roles(["admin"]))):
    delete_user = db.query(O2_auth_model.User).filter(O2_auth_model.User.id == user_id).first()

    if delete_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if delete_user.role == "admin":
        raise HTTPException(status_code=403, detail="Cannot delete another admin")

    db.delete(delete_user)
    db.commit()
    db.refresh(delete_user)

    return {"message": "User deleted successfully"}

#check your profile
@app.get("/profile")
def profile(current_user: dict = Depends(required_roles(["user","admin"]))):
    return {"message": f"Profile of {current_user['username']} ({current_user['role']})"}

#dashboard only for users
@app.get("/user/dashboard")
def user_dashboard(current_user: dict = Depends(required_roles(["user"]))):
    return {"message": "Welcome User"}

#dashboard only for admins
@app.get("/admin/dashboard")
def user_dashboard(current_user: dict = Depends(required_roles(["admin"]))):
    return {"message": "Welcome Admin"}


'''
In FastAPI, Depends() is used for Dependency Injection. It tells FastAPI:
"Before executing this endpoint, run this function and provide its result to me."
Without Depends: You would have to manually call functions and manage their results.
With Depends: FastAPI automatically calls the required functions and injects their returned values into your endpoint.
'''