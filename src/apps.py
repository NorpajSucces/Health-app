import streamlit as st
import pandas as pd
import utils
import plotly.express as px
from datetime import datetime

# --- CONFIG ---
st.set_page_config(page_title="Health Tracker", page_icon="🌿", layout="wide")
utils.init_db()

# --- THEME COLORS ---
PRIMARY_COLOR = "#0F766E"  # Deep Teal (Premium)
SECONDARY_COLOR = "#2DD4BF" # Soft Sage/Teal
BG_COLOR = "#F0FDFA"      # Very Light Mint/White
TEXT_COLOR = "#111827"    # Gray 900

# --- CSS STYLING (MODERN & MINIMAL) ---
st.markdown(f"""
<style>
    /* Import Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    /* Hide Streamlit Branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}

    /* Modern Card Style */
    .st-emotion-cache-16idsys p {{
        font-size: 16px;
    }}
    
    div[data-testid="stMetric"] {{
        background-color: white;
        border: 1px solid #E5E7EB;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        transition: all 0.2s ease;
    }}
    
    div[data-testid="stMetric"]:hover {{
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        border-color: {SECONDARY_COLOR};
        transform: translateY(-2px);
    }}

    /* Custom Buttons */
    .stButton > button {{
        background-color: {PRIMARY_COLOR};
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        transition: all 0.2s;
        letter-spacing: 0.5px;
    }}
    .stButton > button:hover {{
        background-color: {SECONDARY_COLOR};
        color: #064E3B; /* Darker text on light teal hover */
        transform: translateY(-1px);
        box-shadow: 0 4px 6px -1px rgba(15, 118, 110, 0.3);
    }}

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        border-bottom: 2px solid #E5E7EB;
        padding-bottom: 10px;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 45px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 6px;
        border: none;
        color: #6B7280;
        font-weight: 600;
        box-shadow: none;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {PRIMARY_COLOR} !important;
        color: white !important;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
    }}

    /* Custom Classes */
    .stat-card {{
        background: white;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-bottom: 20px;
    }}
    .hero-text {{
        font-size: 2.5rem;
        font-weight: 800;
        color: {PRIMARY_COLOR};
        margin-bottom: 0.5rem;
    }}
    .sub-text {{
        color: #4B5563;
        font-size: 1.1rem;
    }}
    
    /* Input Fields */
    .stTextInput > div > div > input {{
        border-radius: 8px;
        border: 1px solid #D1D5DB;
        padding: 12px;
        color: {TEXT_COLOR};
    }}
    .stTextInput > div > div > input:focus {{
        border-color: {PRIMARY_COLOR};
        box-shadow: 0 0 0 2px {SECONDARY_COLOR}40; /* 40 is opacity hex */
    }}
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
if 'user' not in st.session_state: st.session_state['user'] = None

# ==========================================
# AUTHENTICATION
# ==========================================
def login_page():
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1, mid, c2 = st.columns([1, 2, 1])
    
    with mid:
        st.markdown(f'<div style="text-align: center;"><div class="hero-text">🌿 Health Tracker</div><div class="sub-text">Smart Nutrition & Health Monitoring</div></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])

        with tab_login:
            with st.container():
                st.markdown("<div style='background: white; padding: 40px; border-radius: 16px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05); border: 1px solid #E5E7EB;'>", unsafe_allow_html=True)
                u = st.text_input("Username", key="l_u", placeholder="Enter your username")
                p = st.text_input("Password", type="password", key="l_p", placeholder="••••••")
                st.write("")
                if st.button("Sign In", use_container_width=True, type="primary"):
                    user = utils.login_user(u, p)
                    if user:
                        st.session_state['user'] = user
                        st.rerun()
                    else: st.error("Invalid credentials.")
                st.markdown("</div>", unsafe_allow_html=True)

        with tab_signup:
             with st.container():
                st.markdown("<div style='background: white; padding: 40px; border-radius: 16px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05); border: 1px solid #E5E7EB;'>", unsafe_allow_html=True)
                nu = st.text_input("New Username", placeholder="Choose unique username")
                np_pass = st.text_input("New Password", type="password", placeholder="••••••")
                
                c_a, c_b = st.columns(2)
                age = c_a.number_input("Age", 10, 90, 25)
                gender = c_b.selectbox("Gender", ["Male", "Female"])
                
                c_c, c_d = st.columns(2)
                h = c_c.number_input("Height (cm)", 100, 250, 170)
                w = c_d.number_input("Weight (kg)", 30, 200, 60)
                
                st.write("")
                if st.button("Create Account", use_container_width=True):
                    if utils.register_user(nu, np_pass, age, gender, h, w):
                        st.success("Account created! Please Sign In.")
                    else: st.error("Username already taken.")
                st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# MAIN APP
# ==========================================
def main_app():
    user = st.session_state['user']
    
    # --- HEADER ---
    with st.sidebar:
        st.markdown(f"## 🌿 Your Profile")
        st.markdown(f"**Hi, {user['username']}**")
        st.write("")
        
        st.caption("FILTER DATA")
        selected_date = st.date_input("Select Date", datetime.now(), label_visibility="collapsed")
        
        st.write("")
        st.caption("CURRENT WEIGHT")
        nw = st.number_input("Weight (kg)", value=float(user['weight']), label_visibility="collapsed")
        if nw != user['weight']:
            if st.button("Update Weight"):
                utils.update_user_weight(user['username'], nw)
                user['weight'] = nw
                st.session_state['user'] = user
                st.toast("Weight updated successfully!")
        
        st.markdown("---")
        if st.button("Log Out", use_container_width=True):
            st.session_state['user'] = None
            st.rerun()

    # --- TABS ---
    t1, t2, t3 = st.tabs(["📊 Dashboard", "🥑 Food Log", "🩺 Analysis"])

    # --- TAB 1: DASHBOARD ---
    with t1:
        st.markdown(f"<div class='hero-text' style='font-size: 28px;'>Daily Overview</div>", unsafe_allow_html=True)
        st.markdown(f"<p class='sub-text'>Summary for {selected_date.strftime('%A, %d %B %Y')}.</p>", unsafe_allow_html=True)
        
        agg = utils.get_daily_aggregate(user['username'], selected_date)
        target = utils.get_daily_target(user)
        
        # 1. TOP METRICS
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Calories", f"{agg['energy']:.0f}", f"{agg['energy'] - target['energy']:.0f} kcal", delta_color="inverse")
        m2.metric("Protein", f"{agg['protein']:.1f}g", f"{target['protein']}g Target")
        m3.metric("Carbs", f"{agg['carb']:.1f}g", f"{target['carb']}g Target")
        m4.metric("Fat", f"{agg['fat']:.1f}g", f"{target['fat']}g Target")
        
        st.write("")

        # 2. CHARTS
        c_left, c_right = st.columns([2, 1])
        with c_left:
            st.markdown("##### Nutrient Distribution")
            if agg['energy'] > 0:
                df_macro = pd.DataFrame({
                    'Nutrient': ['Protein', 'Fat', 'Carbs', 'Sugar'],
                    'Value': [agg['protein'], agg['fat'], agg['carb'], agg['sugar']]
                })
                # Premium Palette Chart
                fig = px.pie(df_macro, values='Value', names='Nutrient', hole=0.7, 
                             color_discrete_sequence=[PRIMARY_COLOR, '#F59E0B', '#3B82F6', '#EF4444'])
                fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=300, showlegend=True, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No food data logged today. Start eating! 🥗")
        
        with c_right:
            st.write("")
            st.markdown("##### Progress")
            meals = utils.get_daily_meal_count(user['username'], selected_date)
            
            # Progress bar for calories
            cal_pct = min(agg['energy'] / target['energy'], 1.0)
            
            st.metric("Total Meals", str(meals))
            
            st.write(f"Energy Goal {int(cal_pct*100)}%")
            st.progress(cal_pct)
            
            bmi = user['weight'] / ((user['height']/100) ** 2)
            st.caption(f"BMI Score: {bmi:.1f}")

    # --- TAB 2: FOOD LOG ---
    with t2:
        st.markdown("### 🥗 Food Logger")
        
        food_db = utils.load_food_database()
        names = [""] + food_db['name'].unique().tolist()
        
        if "food_idx" not in st.session_state: st.session_state.food_idx = 0
        
        with st.container():
            st.markdown("<div style='background: white; padding: 20px; border-radius: 12px; border: 1px solid #E5E7EB;'>", unsafe_allow_html=True)
            choice = st.selectbox("Search Food Database", names, index=st.session_state.food_idx, key="sb_food")
            
            temp_data = {}
            new_entry = False
            
            if choice:
                row = food_db[food_db['name'] == choice].iloc[0]
                temp_data = row.to_dict()
                st.info(f"Selected: **{choice}** ({row['energy']} kcal, {row['protein']}g Protein)")
            elif choice == "":
                with st.expander("➕ Add Custom Food"):
                    new_entry = True
                    c_name = st.text_input("Food Name")
                    c1, c2, c3, c4 = st.columns(4)
                    val_e = c1.number_input("Energy (kcal)", 0)
                    val_p = c2.number_input("Protein (g)", 0.0)
                    val_c = c3.number_input("Carb (g)", 0.0)
                    val_f = c4.number_input("Fat (g)", 0.0)
                    
                    if c_name:
                         temp_data = {'name': c_name, 'energy': val_e, 'protein': val_p, 'carb': val_c, 'fat': val_f, 'sugar': 0, 'sodium': 0, 'fiber': 0}
            
            def clear_sb(): st.session_state.food_idx = 0

            if st.button("Add to Log", type="primary", on_click=clear_sb):
                if temp_data:
                    utils.log_food(user['username'], temp_data, selected_date)
                    if new_entry: utils.add_new_food(temp_data)
                    st.toast(f"Added {temp_data['name']} to log!")
                else:
                    st.toast("Please select or enter food details.", icon="⚠️")
            st.markdown("</div>", unsafe_allow_html=True)
        
        st.write("")
        st.markdown("##### Today's Log")
        logs = utils.get_daily_logs(user['username'], selected_date)
        if not logs.empty:
            st.dataframe(
                logs[['food_name', 'energy', 'protein', 'carb', 'fat']],
                use_container_width=True,
                hide_index=True,
                column_config={"food_name": "Food", "energy": "Cal (kcal)", "protein": "Prot (g)", "carb": "Carb (g)", "fat": "Fat (g)"}
            )
        else:
            st.caption("No logs yet.")

    # --- TAB 3: ANALYSIS ---
    with t3:
        st.markdown("### 🩺 AI Health Analysis")
        
        logs_count = utils.get_daily_meal_count(user['username'], selected_date)
        if logs_count < 3:
            st.warning("⚠️ Please log at least 3 meals for accurate AI analysis.")
        else:
            if st.button("Run Health Check", type="primary", use_container_width=True):
                 with st.spinner("Analyzing your nutrition profile..."):
                    agg = utils.get_daily_aggregate(user['username'], selected_date)
                    result = utils.predict_health_risk(user, agg)
                    
                    st.markdown("---")
                    if 'Normal' in result:
                        st.success(f"**Result: {result}**")
                        st.markdown("Your nutrition balance looks great today! Keep it up.")
                    else:
                        st.error(f"**Attention Needed: {result}**")
                        st.markdown(f"The AI has detected potential risks based on your intake. Please balance your diet.")
                    
                    st.markdown("#### Recommended Foods for You")
                    recs = utils.generate_recommendations(user, agg)
                    
                    cols = st.columns(3)
                    for idx, row in recs.iterrows():
                        with cols[idx % 3]:
                            st.markdown(f"""
                            <div style="background: white; padding: 15px; border-radius: 12px; border: 1px solid #E5E7EB; margin-bottom: 10px;">
                                <div style="font-weight: bold; color: {PRIMARY_COLOR};">{row['name']}</div>
                                <div style="font-size: 12px; color: gray;">{row.get('reason', 'Balanced Choice')}</div>
                                <hr style="margin: 8px 0;">
                                <div style="font-size: 13px;">⚡ {row['energy']:.0f} kcal &nbsp; • &nbsp; 🥩 {row['protein']}g Prot</div>
                            </div>
                            """, unsafe_allow_html=True)

if st.session_state['user']: main_app()
else: login_page()