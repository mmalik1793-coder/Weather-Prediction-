import streamlit as st
import pickle
import requests
import pandas as pd
from datetime import datetime

# -------------------------------
# Load Model
# -------------------------------
with open("weather/weather_model.pkl", "rb") as f:
    model = pickle.load(f)

with open("weather/label_encoder.pkl", "rb") as f:
    encoder = pickle.load(f)

# -------------------------------
# Enter Your WeatherAPI Key Here
# -------------------------------
API_KEY = "f1fbdef01b6947cfa6154914260608"

st.set_page_config(
    page_title="Weather Prediction",
    layout="centered"
)

st.title("Weather Prediction")


# -------------------------------
# Get User Location
# -------------------------------
try:
    location = requests.get("https://ipinfo.io/json", timeout=5).json()
    city = location.get("city", "London")
except:
    city = "London"

st.write("Location:", city)

if st.button("Predict Weather"):

    try:
        url = f"https://api.weatherapi.com/v1/current.json?key={API_KEY}&q={city}"

        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            st.error("Weather API Error")
            st.code(response.text)
            st.stop()

        weather = response.json()

        precipitation = weather["current"]["precip_mm"]
        temp = weather["current"]["temp_c"]
        wind = weather["current"]["wind_kph"] / 3.6

        today = datetime.now()

        input_data = pd.DataFrame({
            "precipitation": [precipitation],
            "temp_max": [temp],
            "temp_min": [temp],
            "wind": [wind],
            "year": [today.year],
            "month": [today.month],
            "day": [today.day]
        })

        prediction = model.predict(input_data)
        result = encoder.inverse_transform(prediction)

        st.success(f"🌤 Predicted Weather: {result[0]}")

        st.subheader("Live Weather Data")

        col1, col2, col3 = st.columns(3)

        col1.metric("🌡 Temperature", f"{temp} °C")
        col2.metric("💧 Rain", f"{precipitation} mm")
        col3.metric("💨 Wind", f"{wind:.2f} m/s")

    except Exception as e:
        st.error("Error")
        st.exception(e)