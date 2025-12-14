import pandas as pd
import numpy as np
import joblib
import hashlib
import os
from datetime import datetime
import streamlit as st

# --- CONFIG ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')

USER_DB = os.path.join(DATA_DIR, 'users.csv')
FOOD_DB = os.path.join(DATA_DIR, 'nilai-gizi.csv')
LOG_DB = os.path.join(DATA_DIR, 'food_logs.csv')

# --- LOAD ML ASSETS (CACHED) ---
@st.cache_resource
def load_ai_models():
    """Loads and caches the heavy AI models and artifacts."""
    try:
        # Lazy import to prevent slowdown on startup
        from tensorflow.keras.models import load_model
        
        model_path = os.path.join(ASSETS_DIR, 'best_multilabel_keras_model.keras')
        scaler_path = os.path.join(ASSETS_DIR, 'scaler.joblib')
        mlb_path = os.path.join(ASSETS_DIR, 'mlb_binarizer.joblib')
        features_path = os.path.join(ASSETS_DIR, 'feature_columns.joblib')

        model = load_model(model_path)
        scaler = joblib.load(scaler_path)
        mlb = joblib.load(mlb_path)
        features = joblib.load(features_path)
        
        return model, scaler, mlb, features
    except Exception as e:
        print(f"Error loading models: {e}")
        return None, None, None, None

# --- DATABASE MANAGEMENT ---
def init_db():
    if not os.path.exists(USER_DB) or os.stat(USER_DB).st_size == 0:
        df = pd.DataFrame(columns=['username', 'password', 'age', 'gender', 'height', 'weight'])
        df.to_csv(USER_DB, index=False)
    
    if not os.path.exists(LOG_DB) or os.stat(LOG_DB).st_size == 0:
        df = pd.DataFrame(columns=['username', 'date', 'food_name', 'energy', 'protein', 'fat', 'carb', 'sugar', 'sodium', 'fiber'])
        df.to_csv(LOG_DB, index=False)

def register_user(username, password, age, gender, height, weight):
    init_db()
    try: df = pd.read_csv(USER_DB)
    except: return False

    if username in df['username'].values: return False
    
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    new_user = pd.DataFrame([{
        'username': username, 'password': hashed_pw, 
        'age': age, 'gender': gender, 'height': height, 'weight': weight
    }])
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USER_DB, index=False)
    return True

def login_user(username, password):
    init_db()
    try: df = pd.read_csv(USER_DB)
    except: return None

    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    user = df[(df['username'] == username) & (df['password'] == hashed_pw)]
    return user.iloc[0].to_dict() if not user.empty else None

def update_user_weight(username, new_weight):
    df = pd.read_csv(USER_DB)
    idx = df[df['username'] == username].index
    if not idx.empty:
        df.loc[idx, 'weight'] = new_weight
        df.to_csv(USER_DB, index=False)
        return True
    return False

# --- FOOD LOGIC ---
def load_food_database():
    try:
        df = pd.read_csv(FOOD_DB)
        col_map = {
            'name': 'name', 'energy_kcal': 'energy', 'protein_g': 'protein',
            'fat_g': 'fat', 'carbohydrate_g': 'carb', 'sugar_g': 'sugar',
            'sodium_mg': 'sodium', 'fiber_g': 'fiber'
        }
        df = df.rename(columns=col_map)
        df = df.fillna(0)
        return df
    except:
        return pd.DataFrame(columns=['name', 'energy', 'protein', 'fat', 'carb', 'sugar', 'sodium', 'fiber'])

def add_new_food(food_data):
    df = load_food_database()
    new_row = pd.DataFrame([food_data])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(FOOD_DB, index=False)

def log_food(username, food_item, date_obj=None):
    init_db()
    df = pd.read_csv(LOG_DB)
    
    # Gunakan tanggal yang dipilih atau hari ini
    date_str = date_obj.strftime("%Y-%m-%d") if date_obj else datetime.now().strftime("%Y-%m-%d")
    
    log_entry = {
        'username': username,
        'date': date_str,
        'food_name': food_item['name'],
        'energy': food_item['energy'], 'protein': food_item['protein'],
        'fat': food_item['fat'], 'carb': food_item['carb'],
        'sugar': food_item.get('sugar', 0), 'sodium': food_item.get('sodium', 0),
        'fiber': food_item.get('fiber', 0)
    }
    df = pd.concat([df, pd.DataFrame([log_entry])], ignore_index=True)
    df.to_csv(LOG_DB, index=False)

def get_daily_logs(username, date_obj=None):
    init_db()
    try: df = pd.read_csv(LOG_DB)
    except: return pd.DataFrame()
    
    date_str = date_obj.strftime("%Y-%m-%d") if date_obj else datetime.now().strftime("%Y-%m-%d")
    
    if 'date' in df.columns and 'username' in df.columns:
        return df[(df['username'] == username) & (df['date'] == date_str)]
    return pd.DataFrame()

def get_daily_meal_count(username, date_obj=None):
    logs = get_daily_logs(username, date_obj)
    return len(logs)

def get_daily_aggregate(username, date_obj=None):
    logs = get_daily_logs(username, date_obj)
    if logs.empty:
        return {'energy': 0, 'protein': 0, 'fat': 0, 'carb': 0, 'sugar': 0, 'sodium': 0, 'fiber': 0}
    
    return {
        'energy': logs['energy'].sum(), 'protein': logs['protein'].sum(),
        'fat': logs['fat'].sum(), 'carb': logs['carb'].sum(),
        'sugar': logs['sugar'].sum(), 'sodium': logs['sodium'].sum(),
        'fiber': logs['fiber'].sum()
    }

# --- HEALTH LOGIC ---
def get_daily_target(user_profile):
    if user_profile['gender'] == 'Male':
        return {'energy': 2500, 'protein': 65, 'fat': 75, 'carb': 400, 'fiber': 35, 'sugar': 50, 'sodium': 2000}
    else:
        return {'energy': 2000, 'protein': 60, 'fat': 65, 'carb': 340, 'fiber': 30, 'sugar': 50, 'sodium': 2000}

def predict_health_risk(user_profile, daily_nutrition):
    # Load model on-demand using cache
    model, scaler, mlb, features = load_ai_models()
    
    if model is None: return ["Model Belum Siap"]

    data_input = {
        'Usia': user_profile['age'], 'Tinggi_cm': user_profile['height'],
        'Berat_kg': user_profile['weight'], 'Protein_g': daily_nutrition['protein'],
        'Gula_g': daily_nutrition['sugar'], 'Sodium_mg': daily_nutrition['sodium'],
        'Kalori': daily_nutrition['energy'], 'Karbohidrat_g': daily_nutrition['carb'],
        'Serat_g': daily_nutrition['fiber'], 'Lemak_g': daily_nutrition['fat']
    }

    df = pd.DataFrame([data_input])
    numeric_cols = ['Usia','Tinggi_cm','Berat_kg','Protein_g','Gula_g',
                    'Sodium_mg','Kalori','Karbohidrat_g','Serat_g','Lemak_g']
    
    df[numeric_cols] = scaler.transform(df[numeric_cols])
    df['Jenis_Kelamin_Male'] = 1 if user_profile['gender'] == 'Male' else 0
    df = df.reindex(columns=features, fill_value=0)
    
    proba = model.predict(df)
    y_pred = (proba > 0.5).astype(int)
    labels = mlb.inverse_transform(y_pred)
    
    return labels[0] if labels[0] else ('Normal',)

def generate_recommendations(user_profile, daily_nutrition):
    # Hitung Target & Defisit
    target = get_daily_target(user_profile)
    
    deficit = {
        'protein': max(0, target['protein'] - daily_nutrition['protein']),
        'fiber': max(0, target['fiber'] - daily_nutrition['fiber']),
        'carb': max(0, target['carb'] - daily_nutrition['carb']),
        'energy': max(0, target['energy'] - daily_nutrition['energy'])
    }
    
    df_food = load_food_database()
    
    if 'skor_gizi' not in df_food.columns:
        df_food['skor_gizi'] = 50 + (df_food['protein'] * 2) + (df_food['fiber'] * 3) - (df_food['sugar'] * 1.5)
    
    recs = []
    
    # Kumpulkan rekomendasi beserta ALASANNYA
    if deficit['protein'] > 10:
        candidates = df_food[df_food['protein'] > 8].sort_values(by='protein', ascending=False).head(3).copy()
        candidates['reason'] = "Tinggi Protein" # Tagging
        recs.append(candidates)
            
    if deficit['fiber'] > 5:
        candidates = df_food[df_food['fiber'] > 3].sort_values(by='fiber', ascending=False).head(3).copy()
        candidates['reason'] = "Tinggi Serat" # Tagging
        recs.append(candidates)
            
    if deficit['energy'] > 300:
        candidates = df_food[df_food['skor_gizi'] > 75].sample(n=min(3, len(df_food))).copy()
        candidates['reason'] = "Gizi Seimbang" # Tagging
        recs.append(candidates)
        
    if not recs:
        fallback = df_food.sample(n=3).copy()
        fallback['reason'] = "Variasi Menu"
        return fallback
        
    final_recs = pd.concat(recs).drop_duplicates(subset=['name']).head(5)
    return final_recs