from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database.config import Base
from datetime import datetime

# --- EXISTING EMPLOYEE MODEL ---

class Employee(Base):
    __tablename__ = "employees"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Info - Added 'nullable=False' to ensure data integrity
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    
    # Professional Info
    department = Column(String(50), index=True, nullable=False)
    designation = Column(String(50), nullable=False)
    
    # Financial Data
    salary = Column(Float, nullable=False)
    
    # Analytics Metrics (Scale 1.0 to 5.0)
    performance_score = Column(Float, default=0.0)
    potential_score = Column(Float, default=0.0)
    
    # Metadata
    joining_date = Column(DateTime, default=datetime.utcnow)

    @property
    def performance_label(self):
        """Returns a professional label based on the score."""
        if self.performance_score >= 4.5:
            return "Star"
        elif self.performance_score >= 3.5:
            return "High Performer"
        elif self.performance_score >= 2.5:
            return "Core Player"
        else:
            return "Under Review"

# --- NEW: USER MODEL FOR LOGIN ---

class User(Base):
    """
    Model for Administrative Access. 
    Stores login credentials for the HR Elite System.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False) # Stores the elite2026 password
    full_name = Column(String(100), nullable=True)
    last_login = Column(DateTime, default=datetime.utcnow)