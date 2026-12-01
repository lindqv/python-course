from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

y = apartments["price_kr"]
X = apartments.drop(columns="price_kr")
X = pd.get_dummies(data=X, columns=["district"], dtype=int)

print(X.columns)