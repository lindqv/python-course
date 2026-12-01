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

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("Train shape", X_train.shape, y_train.shape)
print("Test shape", X_test.shape, y_test.shape)