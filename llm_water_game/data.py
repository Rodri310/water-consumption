"""
Data module for LLM Environmental Impact Gamification
Based on: "How Hungry is AI? Benchmarking Energy, Water, and Carbon Footprint of LLM Inference"
arXiv: 2505.09598
"""

import pandas as pd

# ─── LLM Model Database ────────────────────────────────────────────────────────
# Metrics per query based on paper measurements
# Formula: Water (L) = (E_query/PUE × WUE_site) + (E_query × WUE_source)
# Default infra: PUE=1.15, WUE_site=1.8 L/kWh, WUE_source=0.5 L/kWh

MODELS = {
    "Llama 3.2 1B": {
        "company": "Meta",
        "energy_wh": 0.20,
        "water_ml": 3.5,
        "carbon_g": 0.30,
        "eco_score": 1.00,
        "aii_score": 42,
        "category": "Tiny",
        "color": "#22c55e",
        "icon": "🦙",
        "description": "Modelo minúsculo e ultra-eficiente da Meta",
    },
    "GPT-4o mini": {
        "company": "OpenAI",
        "energy_wh": 0.35,
        "water_ml": 3.0,
        "carbon_g": 0.28,
        "eco_score": 0.95,
        "aii_score": 58,
        "category": "Small",
        "color": "#86efac",
        "icon": "🤖",
        "description": "Versão otimizada e leve do GPT-4o",
    },
    "GPT-4.1 nano": {
        "company": "OpenAI",
        "energy_wh": 0.82,
        "water_ml": 6.0,
        "carbon_g": 0.60,
        "eco_score": 0.88,
        "aii_score": 62,
        "category": "Small",
        "color": "#4ade80",
        "icon": "🤖",
        "description": "Nano model otimizado da linha GPT-4.1",
    },
    "Claude 3 Haiku": {
        "company": "Anthropic",
        "energy_wh": 0.40,
        "water_ml": 4.5,
        "carbon_g": 0.32,
        "eco_score": 0.90,
        "aii_score": 55,
        "category": "Small",
        "color": "#a3e635",
        "icon": "🌸",
        "description": "Modelo rápido e eficiente da Anthropic",
    },
    "Gemini 1.5 Flash": {
        "company": "Google",
        "energy_wh": 0.55,
        "water_ml": 5.5,
        "carbon_g": 0.45,
        "eco_score": 0.87,
        "aii_score": 60,
        "category": "Small",
        "color": "#facc15",
        "icon": "✨",
        "description": "Modelo flash otimizado do Google",
    },
    "Llama 3.3 70B": {
        "company": "Meta",
        "energy_wh": 2.40,
        "water_ml": 18.0,
        "carbon_g": 1.80,
        "eco_score": 0.72,
        "aii_score": 78,
        "category": "Medium",
        "color": "#f97316",
        "icon": "🦙",
        "description": "Modelo médio open-source da Meta",
    },
    "GPT-4o": {
        "company": "OpenAI",
        "energy_wh": 0.42,
        "water_ml": 3.0,
        "carbon_g": 0.30,
        "eco_score": 0.92,
        "aii_score": 82,
        "category": "Large",
        "color": "#38bdf8",
        "icon": "🤖",
        "description": "Modelo flagship multimodal da OpenAI",
    },
    "GPT-4.1": {
        "company": "OpenAI",
        "energy_wh": 3.80,
        "water_ml": 27.0,
        "carbon_g": 2.80,
        "eco_score": 0.65,
        "aii_score": 88,
        "category": "Large",
        "color": "#60a5fa",
        "icon": "🤖",
        "description": "Modelo de última geração da OpenAI",
    },
    "Claude 3.5 Sonnet": {
        "company": "Anthropic",
        "energy_wh": 2.10,
        "water_ml": 15.0,
        "carbon_g": 1.60,
        "eco_score": 0.75,
        "aii_score": 87,
        "category": "Large",
        "color": "#c084fc",
        "icon": "🌸",
        "description": "Modelo avançado da Anthropic para raciocínio",
    },
    "DeepSeek-R1 (Azure)": {
        "company": "DeepSeek / Microsoft",
        "energy_wh": 4.74,
        "water_ml": 34.0,
        "carbon_g": 2.50,
        "eco_score": 0.58,
        "aii_score": 91,
        "category": "Reasoning",
        "color": "#fb923c",
        "icon": "🔮",
        "description": "DeepSeek-R1 em infraestrutura Azure otimizada",
    },
    "DeepSeek-R1": {
        "company": "DeepSeek",
        "energy_wh": 29.07,
        "water_ml": 210.0,
        "carbon_g": 17.50,
        "eco_score": 0.15,
        "aii_score": 94,
        "category": "Reasoning",
        "color": "#ef4444",
        "icon": "🔮",
        "description": "Modelo de raciocínio pesado — 65x mais energia que modelos padrão",
    },
}

def get_models_df():
    """Return models as a DataFrame sorted by water consumption."""
    rows = []
    for name, m in MODELS.items():
        rows.append({
            "Model": name,
            "Company": m["company"],
            "Category": m["category"],
            "Energy (Wh)": m["energy_wh"],
            "Water (ml)": m["water_ml"],
            "Carbon (gCO₂e)": m["carbon_g"],
            "Eco Score": m["eco_score"],
            "AII Score": m["aii_score"],
            "Color": m["color"],
            "Icon": m["icon"],
        })
    return pd.DataFrame(rows).sort_values("Water (ml)")


# ─── Real-World Equivalents ────────────────────────────────────────────────────

def get_equivalents(water_ml: float, energy_wh: float, carbon_g: float, n_queries: int):
    """
    Translate abstract metrics into relatable real-world comparisons.
    Returns a list of dicts with: icon, label, value, unit, description
    """
    total_water_ml = water_ml * n_queries
    total_energy_wh = energy_wh * n_queries
    total_carbon_g = carbon_g * n_queries

    equivalents = []

    # Water equivalents
    water_bottles_500ml = total_water_ml / 500
    equivalents.append({
        "icon": "🍶",
        "label": "Garrafas de 500ml",
        "value": round(water_bottles_500ml, 2),
        "unit": "garrafas",
        "description": f"{total_water_ml:.1f} ml de água consumida"
    })

    shower_liters = 9 * 60  # avg 9L/min shower
    shower_seconds = (total_water_ml / 1000) / 9 * 60
    equivalents.append({
        "icon": "🚿",
        "label": "Tempo de Banho",
        "value": round(shower_seconds, 1),
        "unit": "segundos de banho",
        "description": "Média de 9 litros por minuto"
    })

    # Energy equivalents
    led_tv_minutes = (total_energy_wh / 65) * 60  # 65W LED TV
    equivalents.append({
        "icon": "📺",
        "label": "TV LED 65\"",
        "value": round(led_tv_minutes, 1),
        "unit": "minutos ligada",
        "description": "Consumo de uma TV LED de 65 polegadas (65W)"
    })

    smartphone_charges = total_energy_wh / 15  # ~15Wh to full charge
    equivalents.append({
        "icon": "📱",
        "label": "Cargas de Smartphone",
        "value": round(smartphone_charges, 2),
        "unit": "cargas completas",
        "description": "Bateria típica de smartphone (~15Wh)"
    })

    # Carbon equivalents
    km_car = total_carbon_g / 120  # avg 120gCO₂/km
    equivalents.append({
        "icon": "🚗",
        "label": "Km de Carro",
        "value": round(km_car, 3),
        "unit": "km equivalentes",
        "description": "Emissão média de carro (~120g CO₂/km)"
    })

    trees_day = total_carbon_g / (21000 / 365)  # tree absorbs ~21kg/year
    equivalents.append({
        "icon": "🌳",
        "label": "Dias de Absorção de Árvore",
        "value": round(trees_day, 3),
        "unit": "dias de absorção",
        "description": "Uma árvore adulta absorve ~21kg CO₂/ano"
    })

    return equivalents, total_water_ml, total_energy_wh, total_carbon_g


# ─── Global Impact Scenarios ───────────────────────────────────────────────────

SCALE_PRESETS = {
    "1 Consulta": 1,
    "1 Mil": 1_000,
    "1 Milhão": 1_000_000,
    "1 Bilhão": 1_000_000_000,
    "1 Trilhão (estimativa global 2025)": 1_000_000_000_000,
}

GLOBAL_REFERENCES = {
    "water_person_year_liters": 730,       # ~730L/year drinking water/person
    "brazil_pop": 215_000_000,
    "world_pop": 8_000_000_000,
}

def get_global_impact(water_ml_per_query: float, n_queries: int):
    """Compute global impact at scale."""
    total_liters = (water_ml_per_query * n_queries) / 1000
    people_year = total_liters / GLOBAL_REFERENCES["water_person_year_liters"]
    return {
        "total_liters": total_liters,
        "people_drinking_year": people_year,
        "brazil_population_fraction": people_year / GLOBAL_REFERENCES["brazil_pop"],
    }
