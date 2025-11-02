import streamlit as st
import tensorflow as tf
import numpy as np
from PIL import Image
import json

# -----------------------
# Load model and labels
# -----------------------
@st.cache_resource
def load_model_and_labels():
    model = tf.keras.models.load_model("multi_food_model.keras")
    with open("multi_class_names.json", "r") as f:
        labels = json.load(f)
    return model, labels

model, class_names = load_model_and_labels()

try:
    H, W = model.input_shape[1], model.input_shape[2]
    if H is None or W is None:
        H, W = 224, 224
except Exception:
    H, W = 224, 224

# -----------------------
# Calorie reference info
# -----------------------
calories_info = {
    "aloo_paratha": 320,
    "dhokla": 150,
    "dosa": 168,
    "idli": 58,
    "malai_kofta": 360,
    "pizza": 266,
    "puran_poli": 290,
    "samosa": 262,
    "streak": 271,
    "sambar": 120,
    "coconut_chutney": 90,
    "red_chutney": 100,
    "white_chutney": 90,
    "poori": 150,
    "fruits": 80,
}

portion_factors = {"¼x": 0.25, "½x": 0.5, "1x": 1.0, "2x": 2.0}

# -----------------------
# Prediction Helpers
# -----------------------
def preprocess_pil(img: Image.Image, scale_mode: str):
    img = img.resize((W, H))
    arr = tf.keras.utils.img_to_array(img)
    if scale_mode == "Normalize (/255)":
        arr = arr / 255.0
    return np.expand_dims(arr, axis=0)

def predict_image(image, threshold=0.3, scale_mode="Normalize (/255)"):
    x = preprocess_pil(image, scale_mode)
    preds = model.predict(x, verbose=0)[0]
    detected = [(class_names[i], float(preds[i])) for i in range(len(class_names)) if preds[i] >= threshold]
    return detected, preds

# -----------------------
# BMI & Advice
# -----------------------
def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return weight / (height_m ** 2)

def get_bmi_advice(bmi):
    if bmi < 18.5:
        return f"⚠️ BMI: {bmi:.1f} (Underweight). Increase calorie intake slightly."
    elif 18.5 <= bmi < 24.9:
        return f"✅ BMI: {bmi:.1f} (Normal). Maintain a balanced diet."
    elif 25 <= bmi < 29.9:
        return f"⚠️ BMI: {bmi:.1f} (Overweight). Reduce portion size moderately."
    else:
        return f"🚨 BMI: {bmi:.1f} (Obese). Reduce calorie intake significantly."

# -----------------------
# Age & Gender-Based Calorie Recommendation
# -----------------------
def get_daily_calorie_needs(age, gender, bmi):
    """Rough estimate of daily maintenance calories (Mifflin-St Jeor adjusted)."""
    if gender == "Male":
        base = 2500
    else:
        base = 2000

    # Age adjustments
    if age < 18:
        base += 300
    elif 30 <= age < 50:
        base -= 150
    elif age >= 50:
        base -= 300

    # BMI adjustments
    if bmi < 18.5:
        base += 200
    elif bmi >= 25:
        base -= 200

    return base

def get_age_based_guidance(age, gender, bmi):
    if age < 18:
        return "🧒 You are still growing — ensure enough protein, fruits, and balanced calories."
    elif 18 <= age <= 30:
        return "💪 Great age for muscle gain and fitness — maintain a protein-rich balanced diet."
    elif 31 <= age <= 50:
        return "🥗 Focus on portion control, fiber, and hydration to sustain energy."
    else:
        return "🌿 Include calcium, protein, and low-fat meals to maintain metabolism."

# -----------------------
# Streamlit UI
# -----------------------
st.title("🍽️ AI Food Recognition, Calorie & Personalized Diet Guidance")

# Sidebar Inputs
st.sidebar.header("👤 Personal Information")
gender = st.sidebar.selectbox("Gender", ["Male", "Female"])
age = st.sidebar.number_input("Age (years):", min_value=5, max_value=100, value=25)
weight = st.sidebar.number_input("Weight (kg):", min_value=30.0, max_value=200.0, value=60.0)
height = st.sidebar.number_input("Height (cm):", min_value=100.0, max_value=220.0, value=165.0)

bmi = calculate_bmi(weight, height)
bmi_advice = get_bmi_advice(bmi)
age_advice = get_age_based_guidance(age, gender, bmi)
daily_need = get_daily_calorie_needs(age, gender, bmi)

st.sidebar.markdown(f"**{bmi_advice}**")
st.sidebar.markdown(f"**{age_advice}**")
st.sidebar.info(f"💡 Estimated Daily Calorie Need: **{daily_need} kcal/day**")
st.sidebar.markdown("---")

# -----------------------
# Image Upload Section
# -----------------------
uploaded_file = st.file_uploader("📸 Upload your food image...", type=["jpg", "jpeg", "png", "webp"])
threshold = st.slider("Detection Threshold", 0.1, 1.0, 0.3, 0.05)
scale_mode = st.selectbox("Input scaling", ["Normalize (/255)", "Raw (0–255)"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded Image", use_container_width=True)
    st.write("🔍 Analyzing image...")

    detected_items, _ = predict_image(image, threshold, scale_mode)
    detected_foods = [food for food, _ in detected_items]

    if not detected_items:
        st.warning("❌ No food detected. You can add items manually below.")
    else:
        st.subheader("✅ Detected Food Items (Adjust Portion Size)")

    total_calories = 0.0

    for food, confidence in detected_items:
        base = calories_info.get(food.lower())
        st.markdown(f"### 🍛 {food.capitalize()} — Confidence: {confidence:.1%}")

        if base is not None:
            portion = st.selectbox(f"Portion for {food.capitalize()}",
                                   list(portion_factors.keys()), key=f"portion_{food}")
            adjusted = base * portion_factors[portion]
            total_calories += adjusted
            st.write(f"🔥 Estimated Calories: **{adjusted:.0f} kcal** ({portion})")
        else:
            st.info("Calorie info not available for this item.")
        st.markdown("---")

    # Manual Add Section
    st.subheader("➕ Add Missed Food Items Manually")
    manual_food = st.text_input("Enter food name (e.g. 'idli', 'rice', 'sambar'):")
    manual_portion = st.selectbox("Portion size", list(portion_factors.keys()), key="manual_portion")

    if st.button("Add Food"):
        if manual_food.lower() in calories_info:
            base = calories_info[manual_food.lower()]
            added_calories = base * portion_factors[manual_portion]
            total_calories += added_calories
            st.success(f"✅ Added {manual_food.capitalize()} ({manual_portion}) — {added_calories:.0f} kcal")
        else:
            st.error("❌ Food not found in calorie database.")

    # Final Summary
    st.markdown("---")
    st.subheader("🥗 Total Estimated Calories:")
    st.success(f"**{total_calories:.0f} kcal** (including manual additions)")

    remaining = daily_need - total_calories
    st.subheader("💡 Personalized Recommendation:")
    if remaining > 300:
        st.info(f"You can consume around **{remaining:.0f} kcal more** today to meet your energy needs.")
    elif remaining < -300:
        st.warning(f"You’ve exceeded your recommended intake by **{-remaining:.0f} kcal**. Consider reducing portions next meal.")
    else:
        st.success("Perfect! You’re within your ideal calorie range for the day.")

else:
    st.info("Please upload a food image to start analysis.")
