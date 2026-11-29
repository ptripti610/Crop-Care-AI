"""Transparent demo yield estimator, not a trained agricultural ML model."""
BASE_YIELD = {"Wheat": 3.2, "Rice": 3.8, "Maize": 4.5, "Soybean": 1.4, "Cotton": 1.8, "Potato": 20.0}
SOIL_FACTOR = {"Loamy": 1.00, "Clay": 0.92, "Sandy": 0.78, "Black": 1.04, "Alluvial": 1.06}
IRRIGATION_FACTOR = {"Rainfed": 0.82, "Limited": 0.94, "Good": 1.08}

def predict_yield(crop, rainfall, temperature, soil, irrigation, area):
    base = BASE_YIELD[crop]
    rain_factor = max(0.65, min(1.15, 0.75 + rainfall / 3000))
    temperature_factor = max(0.75, 1.0 - abs(temperature - 25) * 0.012)
    estimate = base * rain_factor * temperature_factor * SOIL_FACTOR[soil] * IRRIGATION_FACTOR[irrigation]
    return {
        "yield_per_hectare": estimate,
        "total_tonnes": estimate * area,
        "explanation": "Rule-based demo formula only—not a trained or validated model. Replace with validated regional data before real-world use."
    }
