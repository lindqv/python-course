from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn
from sklearn.linear_model import LinearRegression

DATA = Path(__file__).parent # the folder this .py file is in
df = pd.read_csv(DATA / "apartments.csv")

print(sklearn.__version__)
print(pd.__version__)

print(df.head())
print(df.shape)
print(df.describe())

sorted_average_price = df.groupby("district", sort=False).mean().sort_values(by="price_kr", ascending=False)
print(sorted_average_price)

plt.scatter(x=df["area_m2"], y=df["price_kr"], alpha=0.5)
plt.xlabel("Area (square meters)")
plt.ylabel("Price (kr)")
plt.title("Larger apartments usually cost more")
plt.savefig("scatter_plot.png")

X = df[["area_m2"]]
y = df["price_kr"]
model = LinearRegression()
model.fit(X, y)

print("Model coefficient", model.coef_)
print("Model intercept", model.intercept_)

prediction_data = pd.DataFrame([70], columns=["area_m2"])
prediction = model.predict(prediction_data)
print("Price prediction for 70 square meters", prediction)

prediction_data = pd.DataFrame([30, 70, 120], columns=["area_m2"])
predictions = model.predict(prediction_data)
print("Price prediction for three square meter values", predictions)

# Written exercises
# Exercise 5
# If we want to predict price_kr, the column that is the label (y) is price_kr.
# If I could only choose three columns to use as features (X), I would choose district, area, and year_built.
# This is regression, as we are predicting a continous numerical value.

# Exercise 6
# a) Guess tomorrow's temperature - supervised regression
# b) Sort emails into spam / not spam - supervised classification
# c) Find groups of similar customers, without any labels - unsupervised classification (clustering)
# d) Guess how many minutes a delivery will take - supervised regression
# e) Decide if a photo shows a cat or a dog - supervised classification
# f) Find unusual bank transactions without knowing which ones are fraud - unsupervised classification (anomaly detection)