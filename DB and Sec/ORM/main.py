from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date
from O1_database import get_db, engine
import O2_model
from O3_createTable import create_tables

# Handles application startup and shutdown events, creating database tables on startup if missing.
@asynccontextmanager
async def lifespan(app : FastAPI):
    #initialize db at start
    create_tables()
    yield #Everything before yield executes during application startup.Everything after yield executes during application shutdown.


app=FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "Running"}

class pydBook(BaseModel):
    id:int
    title:str
    author:str
    publish_date:date

@app.post("/books")
#book: Bookstore → Receives the request body and validates it using your Pydantic schema.
# db: Session = Depends(get_db) → Gets a database session through FastAPI's dependency injection.
def create_book(book:pydBook, db: Session= Depends(get_db)):
    new_book = O2_model.classBook(id=book.id, title=book.title, author=book.author, publish_date=book.publish_date)#book not inserted yet
    #model.Book is your SQLAlchemy model.Creates SQLAlchemy object
    db.add(new_book) #adds new book obj to sqlalchemy session...marked for insertion
    db.commit() #Commits the transaction and saves the changes permanently to the database.
    db.refresh(new_book)#Fetches the latest values of the record from the database and updates the Python object.Useful when the database automatically generates values, such as timestamps or auto-incremented IDs.
    return new_book

@app.get("/books")
def get_book(db: Session= Depends(get_db)):
    books = db.query(O2_model.classBook).all()
    return books

'''
- Depends() is FastAPI's dependency injection mechanism.
- It tells FastAPI to execute get_db() and provide its yielded database session.
- That session is received through the variable db.
'''