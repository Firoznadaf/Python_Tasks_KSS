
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

from sklearn.linear_model import LinearRegression, Ridge, ElasticNet
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    AdaBoostRegressor,
    ExtraTreesRegressor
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
# 2. Ridge Regression
# ============================================================

print("\n2. Ridge Regression")

model2 = make_pipeline(
    StandardScaler(),
    Ridge()
)

model2 = evaluate_model("Ridge Regression", model2)


# ============================================================
# 3. Decision Tree Regressor
# ============================================================

print("\n3. Decision Tree Regressor")

model3 = DecisionTreeRegressor(random_state=42)

model3 = evaluate_model("Decision Tree", model3)


# ============================================================
# 4. Random Forest Regressor
# ============================================================

print("\n4. Random Forest Regressor")

model4 = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model4 = evaluate_model("Random Forest", model4)


# ============================================================
# 5. Support Vector Regressor
# ============================================================

print("\n5. Support Vector Regressor")

model5 = make_pipeline(
    StandardScaler(),
    SVR()
)

model5 = evaluate_model("SVR", model5)


# ============================================================
# 6. KNN Regressor
# ============================================================

print("\n6. KNN Regressor")

model6 = make_pipeline(
    StandardScaler(),
    KNeighborsRegressor()
)

model6 = evaluate_model("KNN", model6)


# ============================================================
# 7. Gradient Boosting Regressor
# ============================================================

print("\n7. Gradient Boosting Regressor")

model7 = GradientBoostingRegressor(random_state=42)

model7 = evaluate_model("Gradient Boosting", model7)


# ============================================================
# 8. ElasticNet Regression
# ============================================================

print("\n8. ElasticNet Regression")

model8 = make_pipeline(
    StandardScaler(),
    ElasticNet()
)

model8 = evaluate_model("ElasticNet", model8)


# ============================================================
# 9. AdaBoost Regressor
# ============================================================

print("\n9. AdaBoost Regressor")

model9 = AdaBoostRegressor(random_state=42)

model9 = evaluate_model("AdaBoost", model9)


# ============================================================
# 10. Extra Trees Regressor
# ============================================================

print("\n10. Extra Trees Regressor")

model10 = ExtraTreesRegressor(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model10 = evaluate_model("Extra Trees", model10)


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
    "Ridge Regression": model2,
    "Decision Tree": model3,
    "Random Forest": model4,
    "SVR": model5,
    "KNN": model6,
    "Gradient Boosting": model7,
    "ElasticNet": model8,
    "AdaBoost": model9,
    "Extra Trees": model10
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
