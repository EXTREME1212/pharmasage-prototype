from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


app = FastAPI(title="PharmaSage Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all origins (OK for prototype)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# ML LOGIC (same as Colab)
# ----------------------------

def patent_score(text):
    if not isinstance(text, str):
        return 0.0
    t = text.lower()
    keywords = [
        "novel", "mechanism", "mechanisms", "inhibit",
        "inhibition", "anti-fibrotic", "neuroprotect",
        "pleiotrop", "repurpos"
    ]
    score = sum(1 for k in keywords if k in t) / len(keywords)
    return round(min(1.0, score), 2)


def trial_score(text):
    if not isinstance(text, str):
        return 0.0
    t = text.lower()
    if "phase ii" in t or "phase 2" in t:
        return 0.9
    if "phase iii" in t or "phase 3" in t or "randomized" in t:
        return 0.85
    if "observational" in t or "case" in t:
        return 0.45
    if "preclinical" in t or "in vitro" in t:
        return 0.25
    return 0.2


def market_score(text):
    if not isinstance(text, str):
        return 0.0
    t = text.lower()
    if "unmet" in t or "high need" in t or "high demand" in t:
        return 0.8
    if "interest" in t or "potential" in t:
        return 0.6
    return 0.3


def master_score(p, t, m):
    return round(0.4*p + 0.4*t + 0.2*m, 3)


def confidence_label(score):
    if score >= 0.70:
        return "High"
    elif score >= 0.40:
        return "Medium"
    else:
        return "Low"


# ----------------------------
# API INPUT SCHEMA
# ----------------------------

class AnalyzeRequest(BaseModel):
    drug_name: str
    patent_text: str
    trial_text: str
    market_text: str
    suggested_use: str = ""


# ----------------------------
# ROUTES
# ----------------------------

@app.get("/")
def home():
    return {"message": "PharmaSage backend is running"}


@app.post("/analyze")
def analyze(data: AnalyzeRequest):
    p = patent_score(data.patent_text)
    t = trial_score(data.trial_text)
    m = market_score(data.market_text)
    s = master_score(p, t, m)


    return {
        "drug": data.drug_name,
        "suggested_use": data.suggested_use,
        "patent_score": p,
        "trial_score": t,
        "market_score": m,
        "master_score": s,
        "confidence": confidence_label(s),
        "evidence": {
            "patent": data.patent_text[:250],
            "trial": data.trial_text[:250],
            "market": data.market_text[:200]
        }
    }
