import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

import config
import database as db
import utils
import groq_helper as ai

# Init Database
db.init_db()

# Streamlit Page Config
st.set_page_config(page_title=config.PAGE_TITLE, page_icon=config.PAGE_ICON, layout="wide")

# Sidebar Theme Switcher Option
st.sidebar.markdown("### 🎨 Appearance")
theme_mode = st.sidebar.radio("Select Theme:", ["🌙 Dark Mode", "☀️ Light Mode"], index=0)

bg_image_url = "https://images.unsplash.com/photo-1556386734-4227a180d19e?q=80&w=405&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"

# Ultra-Clear Styling for Both Light and Dark Modes
if theme_mode == "🌙 Dark Mode":
    plotly_font_color = "#f8fafc"
    card_bg = "rgba(30, 41, 59, 0.90)"
    card_border = "#334155"
    text_color = "#f8fafc"
    sub_text_color = "#cbd5e1"
    accent_color = "#38bdf8"
    input_bg = "#1e293b"
    st.markdown(f"""
    <style>
        .stApp {{
            background-image: linear-gradient(rgba(15, 23, 42, 0.88), rgba(15, 23, 42, 0.88)), url("{bg_image_url}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: {text_color} !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: rgba(30, 41, 59, 0.95) !important;
            border-right: 1px solid #334155;
        }}
        section[data-testid="stSidebar"] * {{
            color: #f8fafc !important;
        }}
        div[data-baseweb="input"] input, div[data-baseweb="select"] input {{
            background-color: {input_bg} !important;
            color: #f8fafc !important;
            border-color: #334155 !important;
        }}
        button[data-baseweb="tab"] p {{
            color: #94a3b8 !important;
            font-weight: 600 !important;
        }}
        button[aria-selected="true"] p {{
            color: #38bdf8 !important;
        }}
        p, h1, h2, h3, h4, span, label, caption, div {{
            color: #f8fafc !important;
        }}
    </style>
    """, unsafe_allow_html=True)
else:
    plotly_font_color = "#020617"
    card_bg = "#ffffff"
    card_border = "#cbd5e1"
    text_color = "#020617"
    sub_text_color = "#334155"
    accent_color = "#0284c7"
    input_bg = "#ffffff"
    st.markdown(f"""
    <style>
        /* Light Mode High-Contrast Background Overlay */
        .stApp {{
            background-image: linear-gradient(rgba(248, 250, 252, 0.96), rgba(248, 250, 252, 0.96)), url("{bg_image_url}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            color: #020617 !important;
        }}
        /* Sidebar Contrast */
        section[data-testid="stSidebar"] {{
            background-color: #ffffff !important;
            border-right: 2px solid #cbd5e1 !important;
        }}
        section[data-testid="stSidebar"] * {{
            color: #020617 !important;
            font-weight: 600;
        }}
        /* Form Inputs & Textareas */
        div[data-baseweb="input"], div[data-baseweb="input"] > div, input, textarea, div[data-baseweb="select"] {{
            background-color: #ffffff !important;
            color: #020617 !important;
            border: 1.5px solid #94a3b8 !important;
            font-weight: 500 !important;
        }}
        /* Tabs Typography */
        button[data-baseweb="tab"] p {{
            color: #334155 !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
        }}
        button[aria-selected="true"] p {{
            color: #0284c7 !important;
            font-weight: 800 !important;
        }}
        /* Global Text Crispness */
        p, h1, h2, h3, h4, span, label, caption, .stCaption {{
            color: #020617 !important;
            font-weight: 500;
        }}
        h1, h2, h3, h4 {{
            font-weight: 800 !important;
            color: #020617 !important;
        }}
        .stCaption p {{
            color: #475569 !important;
            font-weight: 600 !important;
        }}
    </style>
    """, unsafe_allow_html=True)

st.sidebar.markdown("---")

# Session State Initialization
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None

# AUTHENTICATION PAGE
if st.session_state.user_id is None:
    st.title(f"{config.PAGE_ICON} Welcome to {config.PAGE_TITLE}")
    st.caption("Please Login or Sign Up to access your personal nutrition dashboard.")
    
    auth_tab1, auth_tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
    
    with auth_tab1:
        st.subheader("Login to Your Account")
        login_user_input = st.text_input("Username", key="l_user")
        login_pass_input = st.text_input("Password", type="password", key="l_pass")
        
        if st.button("Login", type="primary"):
            user = db.login_user(login_user_input, login_pass_input)
            if user:
                st.session_state.user_id = user[0]
                st.session_state.username = user[1]
                st.success(f"Welcome back, {user[1]}!")
                st.rerun()
            else:
                st.error("Invalid Username or Password!")
                
    with auth_tab2:
        st.subheader("Create a New Account")
        reg_user_input = st.text_input("Choose Username", key="r_user")
        reg_pass_input = st.text_input("Choose Password", type="password", key="r_pass")
        
        if st.button("Sign Up"):
            if reg_user_input and reg_pass_input:
                if db.register_user(reg_user_input, reg_pass_input):
                    st.success("Account created successfully! Please switch to Login tab.")
                else:
                    st.error("Username already exists! Choose another one.")
            else:
                st.warning("Please fill in both fields.")

# MAIN DASHBOARD
else:
    st.sidebar.title(f"👤 Hi, {st.session_state.username}!")
    if st.sidebar.button("🚪 Logout", type="secondary"):
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()
        
    st.sidebar.markdown("---")
    st.sidebar.subheader("🎯 Daily Targets")
    
    # Load user specific targets from DB
    u_cal, u_prot, u_carb, u_fat = db.get_user_targets(st.session_state.user_id)

    target_calories = st.sidebar.number_input("Calories Target (kcal)", value=float(u_cal), step=50.0)
    target_protein = st.sidebar.number_input("Protein Target (g)", value=float(u_prot), step=5.0)
    target_carbs = st.sidebar.number_input("Carbs Target (g)", value=float(u_carb), step=5.0)
    target_fats = st.sidebar.number_input("Fats Target (g)", value=float(u_fat), step=5.0)

    # Save target changes to database automatically
    if (target_calories != u_cal or target_protein != u_prot or target_carbs != u_carb or target_fats != u_fat):
        db.update_user_targets(st.session_state.user_id, target_calories, target_protein, target_carbs, target_fats)

    selected_date = st.sidebar.date_input("Select Date", value=date.today()).strftime("%Y-%m-%d")

    st.title("🥗 NutriTracker Dashboard")
    st.caption(f"Tracking metrics for {st.session_state.username} on {selected_date}")

    # Fetch User Data
    logs_df = db.get_logs_by_date(st.session_state.user_id, selected_date)
    water_glasses = db.get_water(st.session_state.user_id, selected_date)

    total_cal = logs_df['calories'].sum() if not logs_df.empty else 0
    total_p = logs_df['protein'].sum() if not logs_df.empty else 0
    total_c = logs_df['carbs'].sum() if not logs_df.empty else 0
    total_f = logs_df['fats'].sum() if not logs_df.empty else 0

    # Fully Responsive Metric Cards HTML Grid
    st.markdown(f"""
    <div style="display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 20px;">
        <div style="flex: 1 1 180px; background: {card_bg}; border: 1.5px solid {card_border}; padding: 16px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);">
            <div style="font-size: 0.88rem; color: {sub_text_color}; font-weight: 700;">Calories</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: {accent_color}; margin-top: 4px;">{int(total_cal)} / {int(target_calories)} kcal</div>
            <div style="font-size: 0.80rem; color: {'#16a34a' if total_cal <= target_calories else '#dc2626'}; font-weight: 700; margin-top: 4px;">
                {'↑' if total_cal > target_calories else '↓'} {abs(int(total_cal - target_calories))} kcal
            </div>
        </div>
        <div style="flex: 1 1 180px; background: {card_bg}; border: 1.5px solid {card_border}; padding: 16px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);">
            <div style="font-size: 0.88rem; color: {sub_text_color}; font-weight: 700;">Protein</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: {accent_color}; margin-top: 4px;">{int(total_p)} / {int(target_protein)} g</div>
        </div>
        <div style="flex: 1 1 180px; background: {card_bg}; border: 1.5px solid {card_border}; padding: 16px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);">
            <div style="font-size: 0.88rem; color: {sub_text_color}; font-weight: 700;">Carbs</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: {accent_color}; margin-top: 4px;">{int(total_c)} / {int(target_carbs)} g</div>
        </div>
        <div style="flex: 1 1 180px; background: {card_bg}; border: 1.5px solid {card_border}; padding: 16px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);">
            <div style="font-size: 0.88rem; color: {sub_text_color}; font-weight: 700;">Fats</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: {accent_color}; margin-top: 4px;">{int(total_f)} / {int(target_fats)} g</div>
        </div>
        <div style="flex: 1 1 180px; background: {card_bg}; border: 1.5px solid {card_border}; padding: 16px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);">
            <div style="font-size: 0.88rem; color: {sub_text_color}; font-weight: 700;">Water</div>
            <div style="font-size: 1.25rem; font-weight: 800; color: {accent_color}; margin-top: 4px;">{water_glasses} Glasses</div>
            <div style="font-size: 0.80rem; color: #16a34a; font-weight: 700; margin-top: 4px;">{water_glasses * 250} ml</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(["➕ Log Food & Water", "📊 Analytics & Charts", "📄 PDF Export", "🤖 AI Nutritionist"])

    # TAB 1: LOG FOOD & WATER
    with tab1:
        col_left, col_right = st.columns([2, 1])
        
        with col_left:
            st.subheader("Food Intake Entry")
            method = st.radio("Logging Method:", ["💬 Text Description (AI)", "✍️ Manual Entry"], horizontal=True)
            
            if method == "💬 Text Description (AI)":
                query = st.text_input("Describe your meal:", placeholder="e.g., 2 egg omelette with 2 brown bread slices")
                meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"], key="txt_meal")
                
                if st.button("Analyze Text & Add", type="primary"):
                    if query:
                        with st.spinner("AI calculating macros..."):
                            ai_res = ai.query_groq_text(query)
                            db.add_food_log(st.session_state.user_id, selected_date, ai_res.get("food_name", query),
                                            ai_res.get("calories", 0), ai_res.get("protein", 0), ai_res.get("carbs", 0), ai_res.get("fats", 0), meal_type)
                            st.success(f"Added '{ai_res.get('food_name', query)}'!")
                            st.rerun()
                    else:
                        st.warning("Please enter a meal description.")

            else:
                ca, cb = st.columns(2)
                fname = ca.text_input("Food Item Name")
                mtype = ca.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"], key="man_meal")
                cal = cb.number_input("Calories (kcal)", min_value=0.0, value=200.0)
                prot = cb.number_input("Protein (g)", min_value=0.0, value=10.0)
                carb = ca.number_input("Carbs (g)", min_value=0.0, value=25.0)
                fat = cb.number_input("Fats (g)", min_value=0.0, value=5.0)
                
                if st.button("Save Entry", type="primary"):
                    if fname:
                        db.add_food_log(st.session_state.user_id, selected_date, fname, cal, prot, carb, fat, mtype)
                        st.success(f"Saved {fname}!")
                        st.rerun()

        with col_right:
            st.subheader("💧 Water Tracker")
            st.info("Goal: 8-10 Glasses (2-2.5L)")
            w_col1, w_col2 = st.columns(2)
            
            if w_col1.button("➕ Add Glass"):
                db.update_water(st.session_state.user_id, selected_date, water_glasses + 1)
                st.rerun()
                
            if w_col2.button("➖ Remove Glass"):
                if water_glasses > 0:
                    db.update_water(st.session_state.user_id, selected_date, water_glasses - 1)
                    st.rerun()
                    
            st.progress(min(water_glasses / 10.0, 1.0))

    # TAB 2: ANALYTICS & CHARTS
    with tab2:
        st.subheader(f"Nutrition Breakdown ({selected_date})")
        
        if not logs_df.empty:
            col_p1, col_p2 = st.columns(2)
            
            with col_p1:
                macro_data = pd.DataFrame({
                    "Macro": ["Protein", "Carbs", "Fats"],
                    "Grams": [total_p, total_c, total_f]
                })
                fig_pie = px.pie(macro_data, values="Grams", names="Macro", title="Macro Ratio (Grams)",
                                 color="Macro", color_discrete_map={"Protein": "#38bdf8", "Carbs": "#facc15", "Fats": "#fb7185"})
                fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color=plotly_font_color)
                st.plotly_chart(fig_pie, use_container_width=True)
                
            with col_p2:
                meal_summary = logs_df.groupby("meal_type")["calories"].sum().reset_index()
                fig_bar = px.bar(meal_summary, x="meal_type", y="calories", title="Calories per Meal", color="meal_type")
                fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color=plotly_font_color)
                st.plotly_chart(fig_bar, use_container_width=True)
                
            st.subheader("Logged Items List")
            for idx, row in logs_df.iterrows():
                l1, l2, l3 = st.columns([3, 4, 1])
                l1.write(f"*{row['food_name']}* ({row['meal_type']})")
                l2.write(f"🔥 {row['calories']} kcal | 🥩 P: {row['protein']}g | 🍞 C: {row['carbs']}g | 🥑 F: {row['fats']}g")
                if l3.button("🗑️", key=f"del_{row['id']}"):
                    db.delete_log(row['id'])
                    st.rerun()
        else:
            st.info("No items logged for this date yet!")

    # TAB 3: PDF EXPORT
    with tab3:
        st.subheader("📄 Export Daily Summary")
        
        if not logs_df.empty:
            pdf_bytes = utils.generate_pdf_report(st.session_state.username, selected_date, logs_df, total_cal, total_p, total_c, total_f, water_glasses)
            st.download_button(
                label="📥 Download Daily PDF Report",
                data=pdf_bytes,
                file_name=f"NutriTracker_{st.session_state.username}_{selected_date}.pdf",
                mime="application/pdf"
            )
        else:
            st.info("Add food logs first to download a PDF report.")

    # TAB 4: AI NUTRITIONIST
    with tab4:
        st.subheader("💬 Ask AI Nutritionist")
        user_query = st.text_area("Ask for diet advice or medical recommendations:", placeholder="e.g., diet for hypothyroidism or high bp")
        
        if st.button("Ask AI", type="primary"):
            with st.spinner("Preparing advice..."):
                context_info = f"User: {st.session_state.username}. Daily Goal: {target_calories} kcal. Consumed Today: {total_cal} kcal, Protein: {total_p}g."
                response_text = ai.query_groq_assistant(user_query, context_info)
                st.markdown("### 🤖 Advice:")
                st.write(response_text)