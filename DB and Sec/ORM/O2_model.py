#defining the table

from O1_database import Base
from sqlalchemy import Column, Integer, String, VARCHAR, Date

class classBook(Base):
    __tablename__="Books"
    id = Column(Integer, primary_key=True, index=True) #An index is not mandatory for searching. Queries work without indexes, but indexes improve query performance by reducing the amount of data the database needs to examine.
    title = Column(String(255), index=True)
    author = Column(String(255))
    publish_date = Column(Date) 