from app.core.database import Base, engine
from app.db.models_ import user

def create_tables():
    Base.metadata.create_all(bind=engine) #create all tables