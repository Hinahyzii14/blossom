from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)

def get_safety_category(score):
    if score >= 80:
        return 'Safe'
    elif score >= 50:
        return 'Moderate'
    else:
        return 'High Risk'

def get_travel_advice(score):
    if score >= 80:
        return "Recommended for Solo Women Travelers"
    elif score >= 50:
        return "Travel with Caution"
    else:
        return "High Alert Zone"

def load_data():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'data', 'women_safety_data.csv')
        df = pd.read_csv(csv_path)
        
        # Calculate Risk Index (Weighted Formula)
        # Formula: 0.5 * Harassment + 0.3 * Assault + 0.2 * Night_Safety
        df['Risk_Index'] = (0.5 * df['Harassment_Index']) + (0.3 * df['Assault_Index']) + (0.2 * df['Night_Safety'])
        df['Risk_Index'] = df['Risk_Index'].round(1)

        # Calculate Women Safety Score
        df['Safety Score'] = 100 - df['Risk_Index']
        df['Safety Score'] = df['Safety Score'].round(1)
        
        # Apply Categorization
        df['Category'] = df['Safety Score'].apply(get_safety_category)
        
        # Apply Travel Advice
        df['Travel_Advice'] = df['Safety Score'].apply(get_travel_advice)
        
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    df = load_data()
    if df.empty:
        return "Error: Could not load data."
    
    # Sort for consistent ranking
    ranked_df = df.sort_values(by='Safety Score', ascending=False).reset_index(drop=True)
    ranked_df['Rank'] = ranked_df.index + 1
    
    countries = sorted(ranked_df['Country'].unique())
    comparison_data = None
    
    if request.method == 'POST':
        country_a = request.form.get('country_a')
        country_b = request.form.get('country_b')
        
        if country_a and country_b:
            data_a = ranked_df[ranked_df['Country'] == country_a].iloc[0].to_dict()
            data_b = ranked_df[ranked_df['Country'] == country_b].iloc[0].to_dict()
            comparison_data = {'A': data_a, 'B': data_b}
            
    return render_template('compare.html', countries=countries, comparison=comparison_data)

def load_seasonal_data():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'data', 'seasonal_safety_data.csv')
        if not os.path.exists(csv_path):
            return pd.DataFrame()
        return pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error loading seasonal data: {e}")
        return pd.DataFrame()

@app.route('/seasonal', methods=['GET', 'POST'])
def seasonal():
    df_seasonal = load_seasonal_data()
    
    # Get list of countries available in seasonal dataset
    if df_seasonal.empty:
        countries = []
    else:
        countries = sorted(df_seasonal['Country'].unique())
        
    selected_country = None
    seasonal_data = []
    analysis = {}
    
    if request.method == 'POST':
        selected_country = request.form.get('country')
        
        if selected_country and not df_seasonal.empty:
            country_data = df_seasonal[df_seasonal['Country'] == selected_country]
            
            if not country_data.empty:
                # Prepare chart data
                # Sort by Month if needed (assuming dataset is ordered or we enforce order)
                # Let's enforce month order using a categorical type if possible, or simple list mapping
                month_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                               'July', 'August', 'September', 'October', 'November', 'December']
                
                # Sort the dataframe by month index
                country_data['Month_Num'] = country_data['Month'].apply(lambda x: month_order.index(x) if x in month_order else -1)
                country_data = country_data.sort_values('Month_Num')
                
                seasonal_data = {
                    'months': country_data['Month'].tolist(),
                    'crime_index': country_data['Crime_Index'].tolist()
                }
                
                # Analysis
                safest_row = country_data.loc[country_data['Crime_Index'].idxmin()]
                riskiest_row = country_data.loc[country_data['Crime_Index'].idxmax()]
                
                analysis = {
                    'safest_month': safest_row['Month'],
                    'safest_score': safest_row['Crime_Index'],
                    'riskiest_month': riskiest_row['Month'],
                    'riskiest_score': riskiest_row['Crime_Index']
                }

    return render_template('seasonal.html', countries=countries, selected_country=selected_country, seasonal_data=seasonal_data, analysis=analysis)

def load_safety_tips():
    try:
        json_path = os.path.join(os.path.dirname(__file__), 'data', 'safety_tips.json')
        if not os.path.exists(json_path):
            return {}
        import json
        with open(json_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading safety tips: {e}")
        return {}

@app.route('/tips', methods=['GET', 'POST'])
def tips():
    all_tips = load_safety_tips()
    countries = sorted(all_tips.keys())
    
    selected_country = None
    country_tips = None
    
    if request.method == 'POST':
        selected_country = request.form.get('country')
        if selected_country and selected_country in all_tips:
            country_tips = all_tips[selected_country]
            
    return render_template('tips.html', countries=countries, selected_country=selected_country, tips=country_tips)

def load_trend_data():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'data', 'safety_trend_data.csv')
        if not os.path.exists(csv_path):
            return {}
        
        df = pd.read_csv(csv_path)
        
        # We need to compare the latest year with the previous year for each country
        # Group by Country
        trends = {}
        for country, group in df.groupby('Country'):
            # Sort by Year descending
            group = group.sort_values('Year', ascending=False)
            
            if len(group) >= 2:
                current = group.iloc[0]
                previous = group.iloc[1]
                
                current_score = current['Crime_Index']
                prev_score = previous['Crime_Index']
                
                if current_score > prev_score:
                    label = "Risk Rising"
                    color = "red"
                    icon = "&#128308;" # Red Circle HTML Entity
                elif current_score < prev_score:
                    label = "Improving Safety"
                    color = "green"
                    icon = "&#128994;" # Green Circle HTML Entity
                else:
                    label = "No Major Change"
                    color = "#f1c40f" # Yellow
                    icon = "&#128993;" # Yellow Circle HTML Entity
                    
                trends[country] = {
                    'label': label,
                    'color': color,
                    'icon': icon,
                    'current_year': int(current['Year']),
                    'prev_year': int(previous['Year'])
                }
        return trends
    except Exception as e:
        print(f"Error loading trend data: {e}")
        return {}

def calculate_place_safety(harassment, assault, night):
    # Formula: 100 - (0.5 * Harassment + 0.3 * Assault + 0.2 * Night_Safety)
    return round(100 - (0.5 * harassment + 0.3 * assault + 0.2 * night), 2)

# 🔹 Reuse Phase 1 rules
checklist_rules = {
    "Low Risk": ["✅ Routine safety precautions", "✅ Enjoy your trip with normal vigilance"],
    "Moderate Risk": ["⚠️ Share live location with family", "⚠️ Avoid late night travel alone", "⚠️ Stay in well-lit areas"],
    "High Risk": ["🚫 Avoid solo travel if possible", "🚫 Register with your embassy", "🚫 Do not carry large amounts of cash", "🚫 Keep emergency contacts ready"]
}

# 🔹 Function to map safety score → risk level → checklist
def travel_checklist(score):
    """
    Input: safety score (0-100)
    Output: tuple (risk level, list of recommended actions)
    """
    if score >= 80:
        level = "Low Risk"
    elif score >= 50:
        level = "Moderate Risk"
    else:
        level = "High Risk"
    
    return level, checklist_rules[level]

def load_place_data():
    try:
        csv_path = os.path.join(os.path.dirname(__file__), 'data', 'tourist_places_safety.csv')
        if not os.path.exists(csv_path):
            return pd.DataFrame()
        
        df = pd.read_csv(csv_path)
        
        # Calculate Place Safety Score
        df['Place_Safety_Score'] = df.apply(
            lambda row: calculate_place_safety(
                row['Harassment_Index'], 
                row['Assault_Index'], 
                row['Night_Safety']
            ), axis=1
        )
        
        # Determine Risk Level
        def get_risk_level(score):
            if score >= 80:
                return 'Safe'
            elif score >= 50:
                return 'Moderate'
            else:
                return 'High Risk'

        def get_risk_label(score):
            if score >= 80:
                return "&#128994; Low Risk" # Green Circle
            elif score >= 50:
                return "&#128993; Moderate Risk" # Yellow Circle
            else:
                return "&#128308; High Risk" # Red Circle
                
        df['Risk_Level'] = df['Place_Safety_Score'].apply(get_risk_level)
        df['Risk_Level_Label'] = df['Place_Safety_Score'].apply(get_risk_label)
        
        return df
    except Exception as e:
        print(f"Error loading place data: {e}")
        return pd.DataFrame()

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    df = load_data()
    
    if df.empty:
        return "Error: Could not load data."

    # Sort by Safety Score descending for rankings
    ranked_df = df.sort_values(by='Safety Score', ascending=False).reset_index(drop=True)
    ranked_df['Rank'] = ranked_df.index + 1
    
    # Load Trends
    trends = load_trend_data()
    
    # Enrich data with trends
    def get_trend_info(country):
        return trends.get(country, {'label': 'N/A', 'color': 'grey', 'icon': ''})

    # Convert to dict records
    all_data = ranked_df.to_dict('records')
    
    # Inject trend data into each record
    for row in all_data:
        row['Trend'] = get_trend_info(row['Country'])
        
    # Re-slice for top lists (now with trend data)
    top_safe = all_data[:10]
    
    # Top 10 Unsafe needs to be sorted by score ascending (lowest first)
    top_unsafe = sorted(all_data, key=lambda x: x['Safety Score'])[:10]
    
    # --- Data for Chart 1: Safety Score (Top 10 Safe) ---
    chart1_labels = [row['Country'] for row in top_safe]
    chart1_data = [row['Safety Score'] for row in top_safe]
    
    # --- Data for Chart 2: Risk Index (High Risk Countries) ---
    chart2_labels = [row['Country'] for row in top_unsafe]
    chart2_data = [row['Risk_Index'] for row in top_unsafe]

    # --- Specific Country Data (POST request) ---
    selected_country_data = None
    checklist_items = None
    
    if request.method == 'POST':
        selected_country = request.form.get('country')
        if selected_country:
            # Find the country in our dataframe
            country_row = df[df['Country'] == selected_country]
            if not country_row.empty:
                row = country_row.iloc[0]
                safety_score = row['Safety Score']
                
                # Get checklist using our helper function
                risk_level, checklist_items = travel_checklist(safety_score)
                
                selected_country_data = {
                    "Country": row['Country'],
                    "Safety_Score": safety_score,
                    "Risk_Level": risk_level,
                    "Harassment": row['Harassment_Index'],
                    "Assault": row['Assault_Index'],
                    "Night_Safety": row['Night_Safety']
                }

    return render_template('dashboard.html', 
                           top_safe=top_safe, 
                           top_unsafe=top_unsafe, 
                           all_countries=all_data,
                           chart1_labels=chart1_labels,
                           chart1_data=chart1_data,
                           chart2_labels=chart2_labels,
                           chart2_data=chart2_data,
                           country_data=selected_country_data,
                           checklist=checklist_items)

@app.route('/tourist-places', methods=['GET', 'POST'])
def tourist_places():
    df = load_place_data()
    
    # Step 1: Get unique countries for the dropdown
    if df.empty:
        all_countries = []
    else:
        all_countries = sorted(df['Country'].unique())
        
    # Get selection from query parameters (GET) or form (POST)
    selected_country = request.values.get('country')
    selected_place = request.values.get('place')
    
    places_for_country = []
    place_data = None
    
    # Step 2: Filter places if country is selected
    chart_labels = []
    chart_scores = []

    if selected_country and not df.empty:
        places_df = df[df['Country'] == selected_country]
        places_for_country = places_df.to_dict('records')
        
        # Calculate scores for all places in the country for the comparison chart
        for index, row in places_df.iterrows():
             h_idx = row['Harassment_Index']
             a_idx = row['Assault_Index']
             n_idx = row['Night_Safety']
             s = round(100 - (0.5 * h_idx + 0.3 * a_idx + 0.2 * n_idx), 2)
             chart_labels.append(row['Place'])
             chart_scores.append(s)
        
        # Step 3: Get specific place details if selected
        if selected_place:
            place_row = places_df[places_df['Place'] == selected_place]
            if not place_row.empty:
                # Recalculate strictly as per requirement to demonstrate rule-based logic in route
                row = place_row.iloc[0]
                harassment = row['Harassment_Index']
                assault = row['Assault_Index']
                night = row['Night_Safety']
                
                # Explicit calculation as requested
                score = round(100 - (0.5 * harassment + 0.3 * assault + 0.2 * night), 2)
                
                # Use the helper function for risk level and checklist
                risk_level_text, recommendations = travel_checklist(score)

                # Map text to emoji label for UI
                risk_emoji_map = {
                    "Low Risk": "&#128994; Low Risk",
                    "Moderate Risk": "&#128993; Moderate Risk",
                    "High Risk": "&#128308; High Risk"
                }

                place_data = {
                    "place": row['Place'],
                    "crime": row['Crime_Index'],
                    "safety": score,
                    "risk": risk_emoji_map.get(risk_level_text, risk_level_text),
                    "recommendations": recommendations,
                    # Keep these for the chart if needed, or just for completeness
                    "Harassment_Index": row['Harassment_Index'],
                    "Assault_Index": row['Assault_Index'],
                    "Night_Safety": row['Night_Safety']
                }
            
    return render_template('tourist_places.html', 
                           all_countries=all_countries,
                           selected_country=selected_country,
                           places_for_country=places_for_country,
                           selected_place=selected_place,
                           place_data=place_data,
                           chart_labels=chart_labels,
                           chart_scores=chart_scores)

if __name__ == "__main__":
    print("----------------------------------------------------------------")
    print("   STARTING WOMEN SAFETY INDEX APPLICATION (v4.1)   ")
    print("   Please wait for 'Running on http://127.0.0.1:5000'   ")
    print("----------------------------------------------------------------")
    app.run(debug=True)
