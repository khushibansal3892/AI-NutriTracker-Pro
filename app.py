import streamlit as st
import datetime
import pandas as pd
import plotly.express as px
import config
import database as db
import groq_helper as groq
import utils

# Page Config
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide"
)

# Initialize Database
db.init_db()

# --- LIGHT BACKGROUND IMAGE & GLASSMORPHISM CUSTOM CSS ---
st.markdown("""
<style>
    /* Full Page Light Background Image */
    .stApp { 
        background: linear-gradient(rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.85)), 
                    url('https://images.unsplash.com/photo-1540420773420-3366772f4999?q=80&w=1920&auto=format&fit=crop') no-repeat center center fixed !important; 
        background-size: cover !important;
        color: #0f172a !important; 
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] { 
        background-color: rgba(255, 255, 255, 0.9) !important; 
        backdrop-filter: blur(10px) !important;
        border-right: 1px solid #cbd5e1 !important; 
    }
    
    /* Inputs, Textareas, Selectboxes */
    div[data-baseweb="input"] > div, 
    div[data-baseweb="base-input"],
    div[data-baseweb="select"] > div,
    input, textarea { 
        background-color: #ffffff !important; 
        color: #0f172a !important; 
        border: 1px solid #cbd5e1 !important; 
        border-radius: 8px !important; 
    }

    /* Input Placeholders */
    input::placeholder, textarea::placeholder {
        color: #64748b !important;
    }
    
    /* Text Labels, Headings & Radio Option Titles */
    div[data-testid="stRadio"] label p,
    div[data-testid="stRadio"] label span,
    label, p, h1, h2, h3, h4, span, .stCaption { 
        color: #0f172a !important; 
    }

    div[data-testid="stRadio"] label p {
        font-weight: 700 !important;
    }
    
    /* Metric Cards Glass effect */
    div[data-testid="stMetric"] { 
        background: rgba(255, 255, 255, 0.85) !important; 
        backdrop-filter: blur(12px) !important;
        border: 1px solid #cbd5e1 !important; 
        padding: 14px !important; 
        border-radius: 12px !important; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.05) !important;
    }
    
    /* Metric Card Text */
    div[data-testid="stMetricLabel"] * { 
        color: #334155 !important; 
        font-weight: 700 !important; 
    }
    div[data-testid="stMetricValue"] * { 
        color: #0284c7 !important; 
        font-weight: 800 !important; 
    }

    /* Navigation Tabs */
    button[data-baseweb="tab"] { 
        color: #475569 !important; 
        font-weight: 700 !important; 
    }
    button[aria-selected="true"] { 
        color: #0284c7 !important; 
        border-bottom: 2px solid #0284c7 !important; 
    }

    /* Dataframe Table Background Fix */
    div[data-testid="stDataFrame"] {
        background-color: #ffffff !important;
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None

# --- AUTHENTICATION SECTION ---
if not st.session_state.logged_in:
    st.title(f"{config.PAGE_ICON} {config.PAGE_TITLE}")
    auth_mode = st.radio("Choose Action", ["Login", "Sign Up"], horizontal=True)
    
    col1, col2 = st.columns([1, 2])
    with col1:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        if auth_mode == "Login":
            if st.button("Login", type="primary"):
                user = db.login_user(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user[0]
                    st.session_state.username = user[1]
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid Username or Password")
        else:
            if st.button("Sign Up", type="primary"):
                if username and password:
                    if db.register_user(username, password):
                        st.success("Account created successfully! Please Login.")
                    else:
                        st.error("Username already exists.")
                else:
                    st.warning("Please fill in all fields.")
    st.stop()

# --- MAIN DASHBOARD (LOGGED IN) ---

# Sidebar
with st.sidebar:
    st.subheader(f"👤 Hi, {st.session_state.username}!")
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()
        
    st.divider()
    selected_date = st.date_input("Select Date", datetime.date.today())
    
    st.divider()
    st.subheader("🎯 Daily Targets")
    
    # Fetch User Targets
    u_cal, u_prot, u_carb, u_fat = db.get_user_targets(st.session_state.user_id)
    
    t_cal = st.number_input("Calories Target (kcal)", value=float(u_cal), step=50.0)
    t_prot = st.number_input("Protein Target (g)", value=float(u_prot), step=5.0)
    t_carb = st.number_input("Carbs Target (g)", value=float(u_carb), step=5.0)
    t_fat = st.number_input("Fats Target (g)", value=float(u_fat), step=5.0)
    
    if st.button("Save Targets"):
        db.update_user_targets(st.session_state.user_id, t_cal, t_prot, t_carb, t_fat)
        st.success("Targets updated!")
        st.rerun()

# Main Screen Data
date_str = selected_date.strftime("%Y-%m-%d")
logs_df = db.get_logs_by_date(st.session_state.user_id, date_str)
water_glasses = db.get_water(st.session_state.user_id, date_str)

# Calculate Totals
tot_cal = logs_df["calories"].sum() if not logs_df.empty else 0
tot_prot = logs_df["protein"].sum() if not logs_df.empty else 0
tot_carb = logs_df["carbs"].sum() if not logs_df.empty else 0
tot_fat = logs_df["fats"].sum() if not logs_df.empty else 0

st.title(f"{config.PAGE_ICON} NutriTracker Dashboard")
st.caption(f"Tracking metrics for **{st.session_state.username}** on **{date_str}**")

# Top Metrics Row
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Calories", f"{int(tot_cal)}/{int(t_cal)} kcal", delta=f"{int(tot_cal - t_cal)} kcal", delta_color="inverse")
m2.metric("Protein", f"{int(tot_prot)}/{int(t_prot)} g", delta=f"{int(tot_prot - t_prot)} g")
m3.metric("Carbs", f"{int(tot_carb)}/{int(t_carb)} g", delta=f"{int(tot_carb - t_carb)} g")
m4.metric("Fats", f"{int(tot_fat)}/{int(t_fat)} g", delta=f"{int(tot_fat - t_fat)} g")
m5.metric("Water", f"{water_glasses} Glasses", delta=f"{water_glasses * 250} ml")

st.divider()

# Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs(["➕ Log Food & Water", "📊 Analytics & Charts", "📄 PDF Export", "🤖 AI Nutritionist"])

# TAB 1: Log Food & Water
with tab1:
    col_food, col_water = st.columns([2, 1])
    
    with col_food:
        st.subheader("Food Intake Entry")
        log_method = st.radio("Logging Method:", ["💬 Text Description (AI)", "📝 Manual Entry"], horizontal=True)
        
        if log_method == "💬 Text Description (AI)":
            meal_desc = st.text_area("Describe your meal:", placeholder="e.g., 2 egg omelette with 2 brown bread slices")
            meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"])
            
            if st.button("Extract & Log Nutrients", type="primary"):
                if meal_desc:
                    with st.spinner("AI analyzing your meal..."):
                        parsed = groq.extract_macros_from_text(meal_desc)
                        if parsed:
                            db.add_food_log(
                                st.session_state.user_id, date_str,
                                parsed.get("food_name", meal_desc),
                                parsed.get("calories", 0),
                                parsed.get("protein", 0),
                                parsed.get("carbs", 0),
                                parsed.get("fats", 0),
                                meal_type
                            )
                            st.success(f"Logged: {parsed.get('food_name')} ({parsed.get('calories')} kcal)")
                            st.rerun()
                        else:
                            st.error("Could not parse meal. Please try again or use manual entry.")
        else:
            with st.form("manual_log"):
                fname = st.text_input("Food Name")
                fcal = st.number_input("Calories (kcal)", min_value=0.0)
                fprot = st.number_input("Protein (g)", min_value=0.0)
                fcarb = st.number_input("Carbs (g)", min_value=0.0)
                ffat = st.number_input("Fats (g)", min_value=0.0)
                fmtype = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"])
                submit = st.form_submit_button("Add Log")
                
                if submit and fname:
                    db.add_food_log(st.session_state.user_id, date_str, fname, fcal, fprot, fcarb, ffat, fmtype)
                    st.success("Food logged successfully!")
                    st.rerun()

    with col_water:
        st.subheader("💧 Water Tracker")
        st.info("Goal: 8-10 Glasses (2-2.5L)")
        w_col1, w_col2 = st.columns(2)
        with w_col1:
            if st.button("➕ Add Glass"):
                db.update_water(st.session_state.user_id, date_str, water_glasses + 1)
                st.rerun()
        with w_col2:
            if st.button("➖ Remove Glass") and water_glasses > 0:
                db.update_water(st.session_state.user_id, date_str, water_glasses - 1)
                st.rerun()

    st.divider()
    st.subheader("📋 Today's Food Log")
    if not logs_df.empty:
        display_df = logs_df[["id", "meal_type", "food_name", "calories", "protein", "carbs", "fats"]].copy()
        st.dataframe(display_df, use_container_width=True)
        
        del_id = st.number_input("Enter Log ID to delete:", min_value=1, step=1)
        if st.button("Delete Log"):
            db.delete_log(del_id)
            st.success("Log deleted!")
            st.rerun()
    else:
        st.info("No meals logged for this date yet.")

# TAB 2: Analytics & Charts
with tab2:
    st.subheader("Nutrient Breakdown")
    if not logs_df.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig_macro = px.pie(
                names=["Protein", "Carbs", "Fats"],
                values=[tot_prot, tot_carb, tot_fat],
                title="Macro Distribution (Grams)",
                color_discrete_sequence=["#0284c7", "#f59e0b", "#ef4444"]
            )
            st.plotly_chart(fig_macro, use_container_width=True)
            
        with c2:
            fig_meal = px.bar(
                logs_df, x="meal_type", y="calories", color="meal_type",
                title="Calories by Meal Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            st.plotly_chart(fig_meal, use_container_width=True)
    else:
        st.info("Log some meals to view analytics.")

# TAB 3: PDF Export
with tab3:
    st.subheader("Export Daily Report")
    if st.button("Generate PDF Report"):
        try:
            pdf_bytes = utils.generate_pdf_report(
                st.session_state.username, 
                date_str, 
                logs_df,
                tot_cal,
                tot_prot,
                tot_carb,
                tot_fat,
                water_glasses,
                t_cal,
                t_prot,
                t_carb,
                t_fat
            )
            st.download_button(
                label="📥 Download PDF",
                data=pdf_bytes,
                file_name=f"NutriTracker_Report_{date_str}.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"Error generating PDF: {e}")

# TAB 4: AI Nutritionist
with tab4:
    st.subheader("🤖 Ask Your AI Nutritionist")
    user_query = st.text_input("Ask a question about your diet, goals, or recommendations:")
    if st.button("Get AI Advice"):
        if user_query:
            context = f"User consumed {tot_cal} kcal, {tot_prot}g protein, {tot_carb}g carbs, {tot_fat}g fats today out of targets: {t_cal} kcal, {t_prot}g prot."
            with st.spinner("Analyzing your metrics..."):
                advice = groq.get_nutrition_advice(user_query, context)
                st.markdown(advice)