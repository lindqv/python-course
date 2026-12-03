from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent
digits = load_digits() # built into scikit-learn, no file needed
churn = pd.read_csv(DATA / "churn.csv")

print(digits.data.shape)
print(digits.target[:10])

plt.imshow(digits.images[0], cmap="Greys")
plt.show()