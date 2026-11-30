from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import sklearn

DATA = Path(__file__).parent # the folder this .py file is in
df = pd.read_csv(DATA / "apartments.csv")

print(sklearn.__version__)
print(pd.__version__)

print(df.head())
print(df.shape)
print(df.describe())

sorted_average_price = df.groupby("district", sort=False).mean().sort_values(by="price_kr", ascending=False)
print(sorted_average_price)
