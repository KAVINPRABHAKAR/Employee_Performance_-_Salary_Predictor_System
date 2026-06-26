from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging

# Configuration Constants
# TIP: In a real production environment, use a .env file for these
DB_USER = "root"
DB_PASS = "NIVAK"  # Replace with your actual password
DB_HOST = "localhost"
DB_NAME = "employee_db"

DATABASE_URL = f"mysql+mysqlconnector://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"

try:
    # pool_size: Number of connections to keep open
    # max_overflow: Extra connections allowed during peak traffic
    # pool_recycle: Prevents "MySQL has gone away" errors by refreshing connections
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_recycle=3600,
        pool_pre_ping=True
    )
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    
    print("Successfully connected to MySQL Engine")

except Exception as e:
    logging.error(f"Error connecting to the database: {e}")
    raise e

# Dependency to get DB session in FastAPI routes
def get_db():
    """
    Creates a new database session for a request and ensures it 
    is closed after the request is finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()