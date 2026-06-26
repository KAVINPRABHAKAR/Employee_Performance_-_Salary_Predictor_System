import random
from app.database.config import SessionLocal, engine, Base
from app.models.employee import Employee

# Initialize the database (creates tables if they don't exist)
Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    
    # Professional Sample Data
    departments = ["Engineering", "Product", "Sales", "Human Resources", "Marketing"]
    designations = {
        "Engineering": ["Senior Engineer", "DevOps Specialist", "Frontend Developer"],
        "Product": ["Product Manager", "UX Designer"],
        "Sales": ["Account Executive", "Sales Manager"],
        "Human Resources": ["HR Business Partner", "Talent Acquisition"],
        "Marketing": ["Growth Lead", "Content Strategist"]
    }

    names = [
        "Alexander Wright", "Sophia Martinez", "Marcus Chen", "Isabella Rossi",
        "Julian Vane", "Elena Gilbert", "David Beckham", "Sarah Connor",
        "Robert Lewan", "Emma Watson"
    ]

    print("--- Starting Database Seeding ---")

    try:
        for name in names:
            dept = random.choice(departments)
            desig = random.choice(designations[dept])
            
            # Create a professional employee record
            new_emp = Employee(
                name=name,
                email=f"{name.lower().replace(' ', '.')}@company.com",
                department=dept,
                designation=desig,
                salary=round(random.uniform(50000, 150000), 2),
                performance_score=round(random.uniform(2.5, 5.0), 1),
                potential_score=round(random.uniform(2.0, 5.0), 1)
            )
            
            db.add(new_emp)
        
        db.commit()
        print(f"Successfully added {len(names)} professional records!")
    
    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()