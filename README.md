# 🌱 Crop Care AI

An original student project starter for agriculture-focused decision support.

## Current features
- **Yield estimate:** transparent rule-based demo estimator using crop, rainfall, temperature, soil, irrigation and farm area.
- **Fertilizer guide:** general crop and soil education notes.
- **Leaf image upload:** image preview with an explicit notice that disease classification is not yet enabled.

> **Important:** The current yield estimator is a heuristic demo, not a trained or validated machine-learning model. The leaf upload does not diagnose disease. Do not use demo outputs as agricultural advice. Use soil-test results and local agricultural expertise.

## Technology
- Python
- Streamlit
- Pillow

## Run locally
1. Install Python 3.10 or newer.
2. Clone this repository:
   ```bash
   git clone https://github.com/ptripti610/Crop-Care-AI.git
   cd Crop-Care-AI
   ```
3. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\\Scripts\\activate
   # macOS/Linux: source .venv/bin/activate
   ```
4. Install dependencies and run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

## Planned development
1. Obtain a suitable, documented crop-yield dataset and build a reproducible train/test pipeline.
2. Train and validate a crop disease image classifier; document classes, dataset licence and evaluation metrics.
3. Add weather integration using server-side secrets (never commit API keys).
4. Add regional recommendations and tests.

## Attribution and project status
This repository contains an independent starter implementation. It was not copied from the public SmartAgricultureAIPlatform repository. Any future third-party datasets, models or libraries will be documented with their licences and attribution.

**Status:** early development; not production-ready.
