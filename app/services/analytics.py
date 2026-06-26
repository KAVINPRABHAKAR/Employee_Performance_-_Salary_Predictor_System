import pandas as pd
import numpy as np

def get_market_prediction(current_salary: float, performance_score: float, dept: str = "General"):
    """
    Standardized projection logic used by both the interactive tool 
    and the employee directory modals.
    
    Formula: 
    $$Predicted = Current \times Multiplier \times Boost$$
    """
    # 1. Performance-Based Multipliers (Standardized 2026 HR Logic)
    if performance_score >= 4.5:
        multiplier = 1.20  # 20% Increase for Elite Performance
    elif performance_score >= 3.5:
        multiplier = 1.12  # 12% Increase for High Performance
    elif performance_score >= 2.5:
        multiplier = 1.08  # 8% Increase for Solid Performance
    else:
        multiplier = 1.05  # 5% Standard Market Adjustment
        
    # 2. Departmental Demand Boost
    # Matches the dropdown values in your Predictor Tool
    high_demand_depts = [
        "Engineering", 
        "Product", 
        "Product / Design", 
        "Engineering (High Demand)",
        "Sales"
    ]
    
    # Apply 5% boost if department is in the high demand list
    dept_boost = 1.05 if dept in high_demand_depts else 1.0
    
    predicted = current_salary * multiplier * dept_boost
    
    # 3. Status Determination (Calculated here to prevent frontend mismatch)
    # If the predicted market rate is higher than current, they are underpaid
    status = "Underpaid" if predicted > current_salary else "Fairly Paid"
    
    return {
        "predicted_salary": round(float(predicted), 2),
        "status": status
    }

def calculate_professional_stats(db_employees):
    """
    Core analytics engine. Converts SQLAlchemy objects to Pandas 
    for high-performance calculations.
    """
    # 1. Handle Empty Database Case
    if not db_employees:
        return {
            "avg_salary": "0",
            "total_budget": "0",
            "avg_perf": 0,
            "top_performers": 0,
            "salary_90th": "0",
            "dept_breakdown": {},
            "dept_details": {}
        }

    # 2. Clean and Convert Data from SQLAlchemy to Dictionary
    data = []
    for e in db_employees:
        # Use a more robust way to handle SQLAlchemy objects
        d = {column.name: getattr(e, column.name) for column in e.__table__.columns}
        data.append(d)
    
    df = pd.DataFrame(data)

    # 3. Perform Global Calculations
    stats = {
        "avg_salary": f"{df['salary'].mean():,.0f}",
        "total_budget": f"{df['salary'].sum():,.0f}",
        "avg_perf": round(float(df['performance_score'].mean()), 2),
        "top_performers": int(df[df['performance_score'] >= 4.5].shape[0]),
        
        # Elite Metric: 90th Percentile
        "salary_90th": f"{np.percentile(df['salary'], 90):,.0f}",
        
        # Headcount breakdown
        "dept_breakdown": df['department'].value_counts().to_dict(),
        "dept_details": {}
    }

    # 4. Department-wise Financial Deep Dive
    for dept in df['department'].unique():
        dept_df = df[df['department'] == dept]
        
        if not dept_df.empty:
            max_row = dept_df.loc[dept_df['salary'].idxmax()]
            min_row = dept_df.loc[dept_df['salary'].idxmin()]
            
            stats["dept_details"][dept] = {
                "avg": f"{dept_df['salary'].mean():,.0f}",
                "max_val": f"{max_row['salary']:,.0f}",
                "max_name": max_row['name'],
                "min_val": f"{min_row['salary']:,.0f}",
                "min_name": min_row['name'],
                "count": len(dept_df)
            }

    return stats