from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import pandas as pd
import joblib
import logging
from db import init_db

# ================= APP =================
app = FastAPI()

# CORS (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= INIT =================
init_db()
logging.basicConfig(filename="app.log", level=logging.INFO)
model = joblib.load("model.pkl")


# ================= HELPERS =================
def usd_to_inr(price, rate):
    return (price * rate) / 31.1035

def purity(val, r):
    return round(val * r, 2)

def make_range(v):
    return {
        "exact": round(v, 2),
        "low": round(v * 0.98, 2),
        "high": round(v * 1.02, 2)
    }


# ================= ROUTES =================
@app.get("/")
def home():
    return {"message": "Backend running 🚀"}


@app.get("/predict")
def predict():

    gold = yf.download("GC=F", period="3mo", progress=False)
    usd  = yf.download("INR=X", period="3mo", progress=False)

    df = pd.DataFrame()
    df["gold"] = gold["Close"]
    df["usd"]  = usd["Close"]

    df["ma5"]  = df["gold"].rolling(5).mean()
    df["ma10"] = df["gold"].rolling(10).mean()
    df["lag1"] = df["gold"].shift(1)
    df["lag2"] = df["gold"].shift(2)
    df["vol"]  = df["gold"].rolling(5).std().fillna(0)
    df["mom"]  = df["gold"].diff().fillna(0)

    df.dropna(inplace=True)

    FEATURES = ["gold","usd","ma5","ma10","lag1","lag2","vol","mom"]

    X = df[FEATURES].iloc[-1:]
    tomorrow_usd = float(model.predict(X)[0])

    rate = df["usd"].iloc[-1]

    today  = usd_to_inr(df["gold"].iloc[-1], rate)
    yday   = usd_to_inr(df["gold"].iloc[-2], rate)
    tom    = usd_to_inr(tomorrow_usd, rate)

    trend = "UP" if tom > today else "DOWN"

    return {
        "trend": trend,
        "yesterday": {
            "24k": purity(yday,1),
            "22k": purity(yday,0.916),
            "18k": purity(yday,0.75)
        },
        "today": {
            "24k": purity(today,1),
            "22k": purity(today,0.916),
            "18k": purity(today,0.75)
        },
        "tomorrow": {
            "24k": make_range(purity(tom,1)),
            "22k": make_range(purity(tom,0.916)),
            "18k": make_range(purity(tom,0.75))
        }
    }
