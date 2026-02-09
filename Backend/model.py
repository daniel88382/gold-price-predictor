import joblib
import numpy as np

model = joblib.load("gold_model.pkl")


def predict_price(gold_usd, usd_inr, volatility):
    X = np.array([[gold_usd, usd_inr, volatility]])
    return float(model.predict(X)[0])

