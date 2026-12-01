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

prediction_data = pd.DataFrame(data=[{
    "area_m2": 65, 
    "rooms": 3,
    "floor": 2,
    "year_built": 1995,
    "district": "Luthagen",
    "distance_center_km": 1.8,
    "balcony": 1,
    "monthly_fee_kr": 3500,
    }])

prediction_data = pd.get_dummies(prediction_data, columns=["district"], dtype=int)
prediction_data = prediction_data.reindex(columns=X.columns, fill_value=0)
print(prediction_data)

prediction_data_manual = pd.DataFrame(data=[{
    "area_m2": 65, 
    "rooms": 3,
    "floor": 2,
    "year_built": 1995,
    "distance_center_km": 1.8,
    "balcony": 1,
    "monthly_fee_kr": 3500,
    "district_Centrum": 0,
    "district_Eriksberg": 0,
    "district_Gottsunda": 0,
    "district_Luthagen": 1,
    "district_Sävja": 0,
    }])

prediction = model.predict(prediction_data)
print("Predicted price", prediction.round())

prediction2 = model.predict(prediction_data_manual)
print("Predicted price manual", prediction2.round())