import pandas as pd
import random

countries = [
    "Canada", "Sweden", "New Zealand", "Australia", "Switzerland", "Finland", "Norway", "Denmark", "Netherlands", "Iceland",
    "United Kingdom", "Germany", "France", "Spain", "Italy", "Japan", "South Korea", "Singapore", "United States", "Brazil",
    "India", "China", "Russia", "South Africa", "Mexico"
]

data = []
for country in countries:
    safety_score = round(random.uniform(50, 100), 2)
    crime_rate = round(random.uniform(0, 10), 2)
    # Inverse correlation for demo purposes
    if safety_score > 80:
        crime_rate = round(random.uniform(0, 3), 2)
    elif safety_score < 60:
        crime_rate = round(random.uniform(5, 10), 2)
        
    data.append({
        "Country": country,
        "SafetyScore": safety_score,
        "CrimeRate": crime_rate,
        "SafetyCategory": "High" if safety_score > 80 else ("Moderate" if safety_score > 60 else "Low")
    })

df = pd.DataFrame(data)
df.to_csv("data/women_safety_index.csv", index=False)
print("Mock data generated successfully!")
