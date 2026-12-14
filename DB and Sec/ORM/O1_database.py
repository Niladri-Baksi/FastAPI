#accesses the dB, creates engine, create Session

from sqlalchemy import create_engine, URL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

SQLALCHEMY_DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)
engine = create_engine(SQLALCHEMY_DATABASE_URL)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base=declarative_base() #to help create tables using py classes. Base is the parent class that provides SQLAlchemy's ORM functionality. declarative_base() creates that parent class.

#this is designed to provide a database session instance that can be injected wherever it is needed across the application—such as into API routes, classes, or objects—so they can interact with the database. or to pass the session to other classes or other instances of a class(obj)
def get_db():
    db = SessionLocal()
    try:
        yield db #single session created for each req that needs a session hence multiple sessions created for whichever service needs it
    finally:
        db.close() #close the session

'''
- SessionLocal() creates a new database session.
- yield db provides that session to the function that needs it.
- db.close() closes the session after the request is finished.
'''
