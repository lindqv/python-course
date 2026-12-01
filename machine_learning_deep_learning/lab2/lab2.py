from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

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

model = LinearRegression()
model.fit(X_train, y_train)
print("R² score on the test data", model.score(X_test, y_test))

print(pd.Series(model.coef_, index=X.columns))