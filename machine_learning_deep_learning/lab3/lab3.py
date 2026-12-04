from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import recall_score

SHOW_PLOTS = False
DATA = Path(__file__).parent
digits = load_digits() # built into scikit-learn, no file needed
churn = pd.read_csv(DATA / "churn.csv")

print(digits.data.shape)
print(digits.target[:10])

plt.imshow(digits.images[0], cmap="Greys")
if SHOW_PLOTS:
    plt.show()

y = digits.target
X = digits.data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

logistic_regression = LogisticRegression(max_iter=5000)
logistic_regression.fit(X_train, y_train)
print("Logistic regression model accuracy", round(logistic_regression.score(X_test, y_test), ndigits=3))

scaled_X_train = X_train / 16
scaled_X_test = X_test / 16
mlp = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
mlp.fit(scaled_X_train, y_train)
print("MLP accuracy", round(mlp.score(scaled_X_test, y_test), ndigits=3))

title = "Confusion matrix"
disp = ConfusionMatrixDisplay.from_estimator(
    mlp,
    scaled_X_test,
    y_test,
    cmap=plt.cm.Blues,
)
disp.ax_.set_title(title)

print(title)
print(disp.confusion_matrix)
if SHOW_PLOTS:
    plt.show()

plt.plot(mlp.loss_curve_)
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.title(f"The loss decreases the fastest at the start.\nThe model was trained for {mlp.n_iter_} epochs")
if SHOW_PLOTS:
    plt.show()

predictions = mlp.predict(X_test)
for (prediction, target, image) in zip(predictions, y_test, digits.images):
    if prediction != target:
        print(f"Target was {target}, but predicted {prediction}")
        plt.imshow(image, cmap="Greys")
        if SHOW_PLOTS:
            plt.show()
        break

# network_sizes = [(5,), (20,), (100,), (100, 50)]
# for size in network_sizes:
#     neural_network = MLPClassifier(hidden_layer_sizes=size, max_iter=1000, random_state=42)
#     neural_network.fit(scaled_X_train, y_train)
#     print("Neural network accuracy for size", size, round(neural_network.score(scaled_X_test, y_test), ndigits=3))


# Using churn data
y = churn["churned"]
X = churn.drop(columns=["churned", "customer_id"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

without_scaler = MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
with_scaler = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42))
without_scaler.fit(X_train, y_train)
with_scaler.fit(X_train, y_train)

print("Accuracy neural network without scaler", without_scaler.score(X_test, y_test))
print("Accuracy neural network with scaler", with_scaler.score(X_test, y_test))

predictions_without = without_scaler.predict(X_test)
predictions_with = with_scaler.predict(X_test)
recall_without = recall_score(y_true=y_test, y_pred=predictions_without, pos_label=1, average="binary")
recall_with = recall_score(y_true=y_test, y_pred=predictions_with, pos_label=1, average="binary")
print("Recall without scaler", round(recall_without ,ndigits=3))
print("Recall with scaler", round(recall_with, ndigits=3))

with_scaler_logistic_regression = make_pipeline(StandardScaler(), LogisticRegression())
with_scaler_logistic_regression.fit(X_train, y_train)
print("Accuracy logistic regression with scaler", with_scaler_logistic_regression.score(X_test, y_test))

# Using the apartment data
apartments = pd.read_csv(DATA / "apartments.csv")
y = apartments["price_kr"]
X = apartments.drop(columns="price_kr")
X = pd.get_dummies(data=X, columns=["district"], dtype=int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("Train shape", X_train.shape, y_train.shape)
print("Test shape", X_test.shape, y_test.shape)

y_scaler = StandardScaler()
y_train_scaled = y_scaler.fit_transform(y_train.to_frame()).ravel()
y_test_scaled = y_scaler.fit_transform(y_test.to_frame()).ravel()

apartment_mlp = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(50, 50), max_iter=5000, random_state=42))
apartment_mlp.fit(X_train, y_train_scaled)
print("Accuracy apartment mlp", round(apartment_mlp.score(X_test, y_test_scaled), ndigits=3))

apartment_linear_regression = LinearRegression()
apartment_linear_regression.fit(X_train, y_train)
print("Accuracy apartment linear regression", round(apartment_linear_regression.score(X_test, y_test), ndigits=3))


# Written answers
# Incorrectly classified digits in the confusion matrix:
# 8 was classified as 1, 2 times
# 6 was classified as 8, 1 time
# 1 was classified as 8, 2 times
# 0 was classified as 4, 1 time

# Trying neural networks of different sizes:
# The sizes (20,), (100,), (100, 50) all give the same accuracy value of 0.981.
# So a bigger network is not always better.
# The size (5,) gives a convergence warning and a lower accuracy of 0.928.

# Finding the first incorrect classification and displaying the image:
# I would not have guessed the right value for this image. 

# The webshop asks: 'Should we use a neural network to predict churn, or the logistic regression
# from earlier?' Give your advice and two reasons.
# I would choose the logistic regression. The churn data is a small table of data of numerical values, 
# so it is better suited to a logistic regression model. If the data was images, sound, text or very large 
# a neural network could be a better fit. Another reason to choose the logistic regression model is 
# the slightly higher accuracy score on the test data: 0.86 compared to 0.85.
# The logistic model is faster to train than the neural network. It is easier to interpret and understand  
# a logistic model from its coefficients, whereras a neural network is more of a black box model.