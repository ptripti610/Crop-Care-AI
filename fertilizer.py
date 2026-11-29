"""Educational crop and soil guidance profiles."""
PROFILES = {
    "Wheat": "Balanced nitrogen supports vegetative growth. Split nitrogen application across suitable growth stages.",
    "Rice": "Manage nitrogen carefully. Apply nutrients in splits and avoid excess application in standing water.",
    "Maize": "Maize generally needs balanced N-P-K nutrition. Apply nitrogen in splits according to crop stage.",
    "Soybean": "Avoid excessive nitrogen. Pay attention to phosphorus, potassium and locally recommended micronutrients.",
    "Cotton": "Use balanced nutrition and split nitrogen and potassium applications where recommended.",
    "Potato": "Potato responds to balanced nutrition and adequate potassium. Avoid unverified high fertilizer doses."
}
SOIL_NOTES = {
    "Loamy": "Loamy soils often have balanced drainage and water retention.",
    "Clay": "Clay soils may retain water and nutrients; avoid fertilizer application immediately before heavy rain.",
    "Sandy": "Sandy soils can leach nutrients quickly; split applications may be useful.",
    "Black": "Black soils can retain moisture; base fertilizer decisions on soil-test results.",
    "Alluvial": "Alluvial soils vary by location; use a current soil test for nutrient planning."
}
def fertilizer_plan(crop, soil):
    return {"guidance": f"{PROFILES[crop]} {SOIL_NOTES[soil]}"}
