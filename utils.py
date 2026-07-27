from fpdf import FPDF

def generate_pdf_report(username, selected_date, logs_df, total_cal, total_p, total_c, total_f, water_glasses):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(0, 10, f"AI NutriTracker - Summary for {username} ({selected_date})", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Total Daily Consumption:", ln=True)
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, f"- Calories: {int(total_cal)} kcal", ln=True)
    pdf.cell(0, 8, f"- Protein: {int(total_p)} g", ln=True)
    pdf.cell(0, 8, f"- Carbs: {int(total_c)} g", ln=True)
    pdf.cell(0, 8, f"- Fats: {int(total_f)} g", ln=True)
    pdf.cell(0, 8, f"- Water Intake: {water_glasses} Glasses ({water_glasses * 250} ml)", ln=True)
    pdf.ln(8)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Logged Food Items:", ln=True)
    pdf.set_font("Arial", '', 10)
    
    for _, row in logs_df.iterrows():
        pdf.cell(0, 7, f"* {row['food_name']} ({row['meal_type']}): {row['calories']} kcal | P:{row['protein']}g C:{row['carbs']}g F:{row['fats']}g", ln=True)
        
    return bytes(pdf.output())