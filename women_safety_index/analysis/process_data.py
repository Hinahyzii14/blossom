import pandas as pd
import os

def process_data():
    # Define file paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_file = os.path.join(base_dir, 'data', 'global_crime_index_raw.csv')
    output_file = os.path.join(base_dir, 'data', 'women_safety_data.csv')

    print(f"Loading data from {input_file}...")
    
    try:
        # Load the dataset
        df = pd.read_csv(input_file)
        
        # Check required columns
        required_columns = ['Country', 'Crime Index']
        if not all(col in df.columns for col in required_columns):
            print(f"Error: Dataset missing required columns: {required_columns}")
            return

        # Select only relevant columns
        processed_df = df[['Country', 'Crime Index']]

        # Data Cleaning
        # 1. Remove rows with missing values
        processed_df = processed_df.dropna()
        
        # 2. Ensure Crime Index is numeric
        processed_df['Crime Index'] = pd.to_numeric(processed_df['Crime Index'], errors='coerce')
        processed_df = processed_df.dropna() # Drop rows where Crime Index wasn't numeric

        # 3. Rename columns to match requirement (Country, Crime_Index)
        processed_df.rename(columns={'Crime Index': 'Crime_Index'}, inplace=True)

        # Export to CSV
        processed_df.to_csv(output_file, index=False)
        print(f"Data successfully processed and saved to {output_file}")
        print(processed_df.head())

    except FileNotFoundError:
        print(f"Error: File not found at {input_file}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    process_data()
