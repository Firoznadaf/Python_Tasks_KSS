
# ============================================================
# House Price Prediction using Regression Algorithms
# Dataset: kc_house_data.csv
# ============================================================

# Import Libraries
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
)
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor

from sklearn.metrics import mean_absolute_error, r2_score


# ============================================================
# Load Dataset
# ============================================================

df = pd.read_csv(r"C:\Python\Scikit-Learn\House Price Prediction\kc_house_data.csv")

print(df.head())

# Selecting input features
X = df[["bedrooms", "bathrooms", "sqft_living", "floors"]]

# Target column
y = df["price"]


# ============================================================
# Split Dataset
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("-"*80)
print("Training Data:", X_train.shape)
print("Testing Data:", X_test.shape)


# ============================================================
# Store Model Performance
# ============================================================

results = []


def evaluate_model(name, model):

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print("\n" + "-"*60)
    print(name)
    print("MAE:", round(mae, 2))
    print("R2 Score:", round(r2, 4))

    results.append({
        "Algorithm": name,
        "MAE": mae,
        "R2 Score": r2
    })

    return model


# ============================================================
# 1. Linear Regression
# ============================================================

print("\n1. Linear Regression")

model1 = LinearRegression()

model1 = evaluate_model("Linear Regression", model1)

# ============================================================
# 2. Decision Tree Regressor
# ============================================================

print("\n2. Decision Tree Regressor")

model2 = DecisionTreeRegressor(random_state=42)

model2 = evaluate_model("Decision Tree", model2)


# ============================================================
# 3. Random Forest Regressor
# ============================================================

print("\n3. Random Forest Regressor")

model3 = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model3 = evaluate_model("Random Forest", model3)


# ============================================================
# 4. Support Vector Regressor
# ============================================================

print("\n4. Support Vector Regressor")

model4 = make_pipeline(
    StandardScaler(),
    SVR()
)

model4 = evaluate_model("SVR", model4)


# ============================================================
# 5. KNN Regressor
# ============================================================

print("\n5. KNN Regressor")

model5 = make_pipeline(
    StandardScaler(),
    KNeighborsRegressor()
)

model5 = evaluate_model("KNN", model5)


# ============================================================
# Compare All Algorithms
# ============================================================

print("\n" + "="*80)
print("COMPARISON OF ALL REGRESSION ALGORITHMS")
print("="*80)

comparison = pd.DataFrame(results)

comparison = comparison.sort_values(by="MAE")

print(comparison.to_string(index=False))


# ============================================================
# Find Best Model
# ============================================================

best_algorithm = comparison.iloc[0]["Algorithm"]

print("\nBest Performing Algorithm:", best_algorithm)

# Map algorithm names to their trained models
models = {
    "Linear Regression": model1,
    "Decision Tree": model2,
    "Random Forest": model3,
    "SVR": model4,
    "KNN": model5,
 
}

best_model = models[best_algorithm]


# ============================================================
# Predict House Price for New Data
# ============================================================

new_house = pd.DataFrame(
    [[3, 2.5, 2000, 2]],
    columns=["bedrooms", "bathrooms", "sqft_living", "floors"]
)

predicted_price = best_model.predict(new_house)

print("\n" + "="*80)
print("HOUSE PRICE PREDICTION")
print("="*80)

print("Bedrooms: 3")
print("Bathrooms: 2.5")
print("Living Area: 2000 sqft")
print("Floors: 2")

print("Predicted House Price: ${:,.2f}".format(
    predicted_price[0]
))
