import streamlit as st
import requests

# --- USER SETTINGS (The only math you do once) ---
PROTEIN_GOAL = 120
CARB_LIMIT = 20

# --- HELPER FUNCTIONS ---
def get_product_data(query, search_type="barcode"):
    if search_type == "barcode":
        url = f"https://world.openfoodfacts.org/api/v2/product/{query}.json"
        response = requests.get(url)
        data = response.json()
        return data['product'] if data.get('status') == 1 else None
    else:
        url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"
        response = requests.get(url)
        data = response.json()
        return data['products'][0] if data.get('products') else None

# --- UI SETUP ---
st.set_page_config(page_title="Keto Verdict", page_icon="🚦", layout="centered")

# Hide standard Streamlit clutter to keep it clean
hide_streamlit_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# --- HEADER: THE "BATTERY" ---
# In a real app, this would save your progress. 
# For MVP, let's assume you've already eaten 5g carbs today.
current_carbs = st.number_input("Carbs Eaten Today (Quick Add):", 0, 50, 5) 
remaining_carbs = CARB_LIMIT - current_carbs

st.write("### 🔋 Daily Carb Battery")
# Visual Progress Bar
bar_color = "green" if current_carbs < 15 else "red"
st.progress(current_carbs / CARB_LIMIT)
st.caption(f"You have **{remaining_carbs}g** left before you break Keto.")

st.divider()

# --- INPUT: SCAN OR SEARCH ---
st.write("### 🔎 What are you looking at?")
input_method = st.radio("", ["Scan Barcode", "Type Name"], horizontal=True, label_visibility="collapsed")

if input_method == "Scan Barcode":
    query = st.text_input("Enter Barcode Number:", placeholder="e.g. 5690560...")
else:
    query = st.text_input("Product Name:", placeholder="e.g. Skyr")

# --- THE LOGIC ---
if query:
    product = get_product_data(query, input_method.split(" ")[0].lower())
    
    if product:
        # Get Data
        name = product.get('product_name', 'Unknown')
        nutriments = product.get('nutriments', {})
        carb_per_100 = int(nutriments.get('carbohydrates_100g', 0)) # Rounded
        prot_per_100 = int(nutriments.get('proteins_100g', 0))
        img = product.get('image_front_small_url')

        # --- THE SIMPLE INTERFACE ---
        col1, col2 = st.columns([1, 3])
        if img: col1.image(img, width=80)
        col2.subheader(name)
        
        # Smart Portion Buttons (No sliders!)
        st.write("👇 **How much?**")
        portion = st.radio("Portion:", [
            "Just a taste (30g)", 
            "Small Bowl / Scoop (100g)", 
            "Big Meal (250g)", 
            "The Whole Tub (400g)"
        ], horizontal=True, label_visibility="collapsed")
        
        # Calculate Logic
        grams = int(portion.split("(")[1][:-2])
        this_carb = round((carb_per_100 * grams) / 100)
        this_prot = round((prot_per_100 * grams) / 100)
        
        # --- THE VERDICT (THE TRAFFIC LIGHT) ---
        st.divider()
        
        if this_carb == 0:
            st.success(f"🟢 **FREE PASS**")
            st.write(f"This is basically air. Eat as much as you want.")
            
        elif this_carb <= 5:
            st.success(f"🟢 **GO FOR IT**")
            st.write(f"Only **{this_carb}g carbs**. Safe.")
            
        elif this_carb <= 10:
            st.warning(f"🟡 **CAUTION**")
            st.write(f"This hits **{this_carb}g carbs**. That's half your daily limit!")
            
        else:
            st.error(f"🔴 **STOP**")
            st.write(f"This is **{this_carb}g carbs**. It will wreck your ketosis.")

        # Protein Bonus Info
        if this_prot > 20:
             st.info(f"💪 **Good News:** This adds **{this_prot}g protein**. Huge win.")
             
    else:
        st.write("Couldn't find that one. Try checking the spelling.")
