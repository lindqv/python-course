from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.pipeline import Pipeline
from sklearn.neighbors import KNeighborsClassifier

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

# Part 1: Apartments
# Exercise 1
y = apartments["price_kr"]
X = apartments.drop(columns="price_kr")
X = pd.get_dummies(data=X, columns=["district"], dtype=int)
print(X.columns)

# Exercise 2
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("Train shape", X_train.shape, y_train.shape)
print("Test shape", X_test.shape, y_test.shape)

# Exercise 3
linear_regression = LinearRegression()
linear_regression.fit(X_train, y_train)
print("R² score on the test data", linear_regression.score(X_test, y_test))

# Exercise 4
print(pd.Series(linear_regression.coef_, index=X.columns))

# Exercise 5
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

prediction = linear_regression.predict(prediction_data)
print(f"Predicted price: {round(prediction.item()):,} kr")

# Part 2: Webshop
# Exercise 6
print(churn.value_counts())
print("Left (churned)", (churn["churned"] == 1).sum())
print("Stayed", (churn["churned"] == 0).sum())

# Exercise 7
y = churn["churned"]
X = churn.drop(columns="churned")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

logistic_regression = LogisticRegression(max_iter=1000)
logistic_regression.fit(X_train, y_train)
print("Accuracy on the test data for logistic regression", logistic_regression.score(X_test, y_test))

# Exercise 8
print("Probability of not churning (staying) on left, Probability of churning (leaving) on right")
print(logistic_regression.predict_proba(X_test.head()))

# Exercise 9
decision_tree = DecisionTreeClassifier(max_depth=3, random_state=42)
decision_tree.fit(X_train, y_train)
print("Accuracy on the test data for decision tree", decision_tree.score(X_test, y_test))

# Exercise 10
print(export_text(decision_tree, feature_names=list(X.columns)))

# Exercise 11
grouper = Pipeline(steps=[
    ("scaler", StandardScaler()), 
    ("kmeans", KMeans(n_clusters=3, n_init=10, random_state=42))
    ])

columns_to_use = ["orders_last_year", "avg_order_value"]
grouper.fit(X[columns_to_use], y)

X["group"] = grouper.predict(X[columns_to_use])
print(X.groupby("group").mean())
print(X["group"].value_counts())

# Exercise 12
n_neighbors = [1, 5, 15]
for k in n_neighbors:
    classifier = KNeighborsClassifier(n_neighbors=k)
    classifier.fit(X_train, y_train)
    print("Accuracy for n_neighbors =", k, classifier.score(X_test, y_test))

# Written answers:
# Exercise 4
# A balcony adds 146 376 kr.
# One extra km from the centre decreases the cost by 108 986 kr.

# Exercise 9
# The accuracy of the decision tree is 0.855.
# Compared to the logistic regression accuracy of 0.835, the accuracies are almost the same.

# Exercise 10
# The feature that the decision tree asks about first is "is days_since_last_order <= 185.50?"
# It makes sense for a webshop.

# Exercise 11
# Group with 527 customers: makes the fewest orders with a lower average value 
#                           (average 5.6 orders last year, 456 kr each)
# Group with 291 customers: makes the most orders with about the same average value as the group above 
#                           (average 11 orders last year, 460 kr each)
# Group with 182 customers: makes a moderate number of orders, but with a higher average value 
#                           (average 7.8 orders last year, 960 kr each)

# Exercise 12
# The k value that gives me the highest accuracy for a k nearest neighbours classifier is 15.
# Here are the accuracy results in detail:
# Accuracy for n_neighbors = 1 0.77
# Accuracy for n_neighbors = 5 0.825
# Accuracy for n_neighbors = 15 0.84