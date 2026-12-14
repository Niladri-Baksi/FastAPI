#creating the table

from O1_auth_database import Base, engine
import O2_auth_model

def create_tables():
    Base.metadata.create_all(bind=engine) #create all tables #sqlalchemy stores all table in metadata from model