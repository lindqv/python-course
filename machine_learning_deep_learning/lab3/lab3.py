from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

DATA = Path(__file__).parent
digits = load_digits() # built into scikit-learn, no file needed
churn = pd.read_csv(DATA / "churn.csv")

print(digits.data.shape)
print(digits.target[:10])

plt.imshow(digits.images[0], cmap="Greys")
#plt.show()

y = digits.target
X = digits.data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

logistic_regression = LogisticRegression(max_iter=5000)
logistic_regression.fit(X_train, y_train)
print("Logistic regression model accuracy", round(logistic_regression.score(X_test, y_test), ndigits=3))

scaled_X_train = X_train / 16
scaled_X_test = X_test / 16
first_neural_network = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
first_neural_network.fit(scaled_X_train, y_train)
print("First neural network accuracy", round(first_neural_network.score(scaled_X_test, y_test), ndigits=3))
