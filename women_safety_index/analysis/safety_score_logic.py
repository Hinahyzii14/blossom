import pandas as pd
import os

def calculate_and_categorize():
    # Define file paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_file = os.path.join(base_dir, 'data', 'women_safety_data.csv')
    
    print(f"Loading data from {input_file}...")
    
    try:
        # 1. Load the CSV file
        df = pd.read_csv(input_file)
        
        # 2. Calculate Women Safety Score (100 - Crime_Index)
        df['Safety Score'] = 100 - df['Crime_Index']
        df['Safety Score'] = df['Safety Score'].round(1)
        
        # 3. Categorize countries into Safety Levels
        def get_category(score):
            if score >= 80:
                return 'Safe'
            elif score >= 50:
                return 'Moderate'
            else:
                return 'High Risk'
        
        df['Category'] = df['Safety Score'].apply(get_category)
        
        # 4. Sort the dataset (Safest first)
        df_sorted = df.sort_values(by='Safety Score', ascending=False)
        
        # Display top 5 Safest and Riskiest for verification
        print("\n--- Top 5 Safest Countries ---")
        print(df_sorted[['Country', 'Safety Score', 'Category']].head(5))
        
        print("\n--- Top 5 Riskiest Countries ---")
        print(df_sorted[['Country', 'Safety Score', 'Category']].tail(5))
        
        # 5. Prepare data for visualization (e.g., export or return)
        # In a real app, this sorted DataFrame would be passed to the frontend
        
        print("\nLogic implementation complete. Data is ready for visualization.")
        return df_sorted

    except FileNotFoundError:
        print(f"Error: File not found at {input_file}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    calculate_and_categorize()
