# ============================================================
# Used Car Price Prediction using Regression Algorithms
# Dataset: cardata.csv
# ============================================================

# Import Libraries
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline

from sklearn.linear_model import LinearRegression, Ridge, ElasticNet
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    AdaBoostRegressor
)
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor

from sklearn.metrics import mean_absolute_error


# ============================================================
# Load Dataset
# ============================================================

df = pd.read_csv(r"C:\Python\Scikit-Learn\Car Data\cardata.csv")

print(df.head())


# ============================================================
# Select Input Features and Target
# ============================================================

X = df[
    [
        "Year",
        "Present_Price",
        "Kms_Driven",
        "Fuel_Type",
        "Seller_Type",
        "Transmission",
        "Owner"
    ]
]

# Target column
y = df["Selling_Price"]


# ============================================================
# Preprocessing
# ============================================================

numeric_features = [
    "Year",
    "Present_Price",
    "Kms_Driven",
    "Owner"
]

categorical_features = [
    "Fuel_Type",
    "Seller_Type",
    "Transmission"
]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"),
         categorical_features)
    ]
)


# ============================================================
# Split Dataset
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# ============================================================
# Store Model Performance
# ============================================================

results = []
models = {}


def evaluate_model(name, model):

    pipeline = make_pipeline(
        preprocessor,
        model
    )

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)

    print("\n" + "-" * 60)
    print(name)
    print("MAE:", round(mae, 4), "Lakhs")

    results.append({
        "Algorithm": name,
        "MAE": mae
    })

    models[name] = pipeline

    return pipeline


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

model2 = Ridge()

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

model5 = SVR()

model5 = evaluate_model("SVR", model5)


# ============================================================
# 6. KNN Regressor
# ============================================================

print("\n6. KNN Regressor")

model6 = KNeighborsRegressor()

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

model8 = ElasticNet()

model8 = evaluate_model("ElasticNet", model8)


# ============================================================
# 9. AdaBoost Regressor
# ============================================================

print("\n9. AdaBoost Regressor")

model9 = AdaBoostRegressor(random_state=42)

model9 = evaluate_model("AdaBoost", model9)

# ============================================================
# Compare All Algorithms
# ============================================================

print("\n" + "=" * 80)
print("COMPARISON OF ALL REGRESSION ALGORITHMS")
print("=" * 80)

comparison = pd.DataFrame(results)

comparison = comparison.sort_values(by="MAE")

print(comparison.to_string(index=False))


# ============================================================
# Find Best Model
# ============================================================

best_algorithm = comparison.iloc[0]["Algorithm"]

print("\nBest Performing Algorithm:", best_algorithm)

best_model = models[best_algorithm]


# ============================================================
# Predict Selling Price for a New Car
# ============================================================

new_car = pd.DataFrame(
    [[2016, 5.59, 27000, "Petrol", "Dealer", "Manual", 0]],
    columns=[
        "Year",
        "Present_Price",
        "Kms_Driven",
        "Fuel_Type",
        "Seller_Type",
        "Transmission",
        "Owner"
    ]
)

predicted_price = best_model.predict(new_car)


# ============================================================
# Display Final Prediction
# ============================================================

print("\n" + "=" * 80)
print("USED CAR PRICE PREDICTION")
print("=" * 80)

print("Year: 2016")
print("Present Price: 5.59 Lakhs")
print("Kilometers Driven: 27000")
print("Fuel Type: Petrol")
print("Seller Type: Dealer")
print("Transmission: Manual")
print("Previous Owners: 0")

print("\nPredicted Selling Price: Rs. {:.2f} Lakhs".format(
    predicted_price[0]
))
