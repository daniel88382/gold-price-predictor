import yfinance as yf
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor

print("Downloading data...")

gold = yf.download("GC=F", period="2y", progress=False)
usd  = yf.download("INR=X", period="2y", progress=False)

df = pd.DataFrame()
df["gold"] = gold["Close"]
df["usd"]  = usd["Close"]

# features
df["ma5"]  = df["gold"].rolling(5).mean()
df["ma10"] = df["gold"].rolling(10).mean()
df["lag1"] = df["gold"].shift(1)
df["lag2"] = df["gold"].shift(2)
df["vol"]  = df["gold"].rolling(5).std().fillna(0)
df["mom"]  = df["gold"].diff().fillna(0)

df["target"] = df["gold"].shift(-1)

df.dropna(inplace=True)

FEATURES = ["gold","usd","ma5","ma10","lag1","lag2","vol","mom"]

X = df[FEATURES]
y = df["target"]

model = RandomForestRegressor(n_estimators=300)
model.fit(X, y)

joblib.dump(model, "model.pkl")

print("✅ Model trained successfully")
