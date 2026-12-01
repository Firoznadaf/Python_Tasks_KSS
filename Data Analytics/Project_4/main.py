
# =====================================================================================
# PROJECT TITLE: HOUSE SALES DATA ANALYSIS
# =====================================================================================
# DATASET      : kc_house_data.csv (id, price, bedrooms, bathrooms, sqft_living, ...)
# TOOLS USED   : Pandas (data analysis), NumPy (calculations), Matplotlib (graphs)
#
# STORY:
# King County's housing market includes affordable starter homes to luxury
# properties worth millions of dollars. In this project, we explore house sales
# data, clean missing values, analyze house prices, compare bedroom categories,
# group houses into price categories, and visualize housing market trends.
#
# Finally, we answer three important questions:
#
# "Which bedroom category has the highest average house price?
#  Which price category is the most common?
#  What is the distribution pattern of house prices?"
#
# HOW TO RUN : Keep this main.py file and kc_house_data.csv in the same folder,
#              then run: python main.py
#
# NOTE       : All 6 graphs are saved in the "pictorial_analysis" folder.
# =====================================================================================


# Import libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os


# ================================================================
# SCENARIO 1: DATA LOADING & PREPROCESSING
# ================================================================

# 1. Load dataset using Pandas.
# 2. Display:
#    First 5 rows (head())
#    Last 5 rows (tail())
#    Shape of dataset
# 3. Check required columns.
# 4. Check missing values in:
#    Bedrooms, Bathrooms, Sqft_living, Price
# 5. Convert columns into numeric values.
# 6. Handle missing values:
#    Bedrooms -> Mode
#    Bathrooms -> Mean
#    Sqft_living -> Mean
#    Price -> Mean
# ================================================================

# =====================================================================================
# PROJECT FOLDER PATH
# =====================================================================================

project_folder = r"C:\Python\Data Analytics\Project_4"

# Load dataset
data = pd.read_csv(
    os.path.join(project_folder, "kc_house_data.csv")
)

# Create folder to save graphs
output_folder = os.path.join(
    project_folder,
    "pictorial_analysis"
)

os.makedirs(output_folder, exist_ok=True)

# Display first 5 rows
print("\nFirst 5 Rows:")
print(data.head())

# Display last 5 rows
print("\nLast 5 Rows:")
print(data.tail())


# Display dataset shape
print("\nDataset Shape:")
print(data.shape)

# Display column names
print("\nColumn Names:")
print(data.columns.tolist())

# Check required columns
required_columns = [
    'id', 'price', 'bedrooms', 'bathrooms', 'sqft_living'
]

missing_columns = [
    col for col in required_columns
    if col not in data.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

if data.empty:
    raise ValueError("Dataset is empty.")

# Check missing values
columns = ['bedrooms', 'bathrooms', 'sqft_living', 'price']

print("\nMissing Values Before Handling:")
print(data[columns].isnull().sum())

# Convert columns into numeric
for col in columns:
    data[col] = pd.to_numeric(
        data[col], errors='coerce'
    )

# Fill missing Bedrooms with Mode
if data['bedrooms'].notna().sum() == 0:
    raise ValueError("No valid Bedrooms values found.")

data['bedrooms'] = data['bedrooms'].fillna(
    data['bedrooms'].mode()[0]
)

# Fill missing Bathrooms with Mean
if data['bathrooms'].notna().sum() == 0:
    raise ValueError("No valid Bathrooms values found.")

data['bathrooms'] = data['bathrooms'].fillna(
    data['bathrooms'].mean()
)

# Fill missing Sqft_living with Mean
if data['sqft_living'].notna().sum() == 0:
    raise ValueError("No valid Sqft_living values found.")

data['sqft_living'] = data['sqft_living'].fillna(
    data['sqft_living'].mean()
)

# Fill missing Price with Mean
if data['price'].notna().sum() == 0:
    raise ValueError("No valid Price values found.")

data['price'] = data['price'].fillna(
    data['price'].mean()
)

# Display cleaned data
print("\nCleaned Data:")
print(data[columns].head())

# Missing values after cleaning
print("\nMissing Values After Handling:")
print(data[columns].isnull().sum())

# Display data types
print("\nData Types:")
print(data.dtypes)

print("\nData Preprocessing Completed!")

# Create folder to save graphs
output_folder = "pictorial_analysis"

os.makedirs(output_folder, exist_ok=True)

# ================================================================
# SCENARIO 2: LINE GRAPH (HOUSE PRICE TREND)
# ================================================================

# 1. Select first 10 houses.
# 2. Select House ID and Price.
# 3. Convert Price into NumPy array.
# 4. Plot line graph:
#    X-axis -> House Index
#    Y-axis -> House Price
# 5. Add title and axis labels.
# 6. Save the graph.
# ================================================================

# Select first 10 houses

first_ten = data[['id', 'price']].head(10)

print("\nFirst 10 Houses:")
print(first_ten)

# Convert Price into NumPy array
prices_ten = first_ten['price'].to_numpy()

print("\nNumPy Price Array:")
print(prices_ten)

# Plot line graph
plt.figure(figsize=(10, 5))

plt.plot(
    np.arange(len(prices_ten)),
    prices_ten,
    marker='o',
    color='blue'
)

plt.title("House Prices - First 10 Houses")
plt.xlabel("House Index")
plt.ylabel("House Price")

plt.grid(True)
plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "house_prices_line.png")
)

plt.show()
plt.close()

# Find highest and lowest priced houses in first 10
highest_i = prices_ten.argmax()
lowest_i = prices_ten.argmin()

print(
    "\nHighest Priced House:",
    first_ten['id'].iloc[highest_i],
    prices_ten[highest_i]
)

print(
    "Lowest Priced House:",
    first_ten['id'].iloc[lowest_i],
    prices_ten[lowest_i]
)

# ================================================================
# SCENARIO 3: FILTERING + BAR CHART
# ================================================================

# 1. Filter houses where:
#    Price > 1000000
# 2. Count expensive houses by Bedrooms.
# 3. Select top 10 bedroom categories.
# 4. Convert results into NumPy arrays.
# 5. Plot bar chart:
#    X-axis -> Bedrooms
#    Y-axis -> Number of Houses
# 6. Rotate x-axis labels.
# 7. Save the graph.
# ================================================================

# Filter expensive houses
expensive_houses = data[data['price'] > 1000000]

print("\nTotal Houses:", len(data))

print(
    "Expensive Houses (Above 1 Million):",
    len(expensive_houses)
)

print("\nExpensive Houses:")
print(expensive_houses.head())

# Count expensive houses by Bedrooms
bedroom_counts = expensive_houses['bedrooms'].value_counts()

print("\nExpensive Houses by Bedrooms:")
print(bedroom_counts)

# Select top 10 bedroom categories
top_10 = bedroom_counts.head(10).sort_index()

print("\nTop 10 Bedroom Categories:")
print(top_10)

# Convert into NumPy arrays
bedrooms = top_10.index.to_numpy()
counts = top_10.values

# Plot bar chart
plt.figure(figsize=(10, 5))

plt.bar(
    bedrooms.astype(str),
    counts,
    color='orange'
)

plt.title("Expensive Houses by Bedrooms")
plt.xlabel("Number of Bedrooms")
plt.ylabel("Number of Houses")

plt.xticks(rotation=45)
plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "expensive_houses_bar.png")
)

plt.show()
plt.close()

# ================================================================
# SCENARIO 4: AGGREGATION + PIE CHART
# ================================================================

# 1. Count number of houses per Bedroom category.
# 2. Select top 5 bedroom categories.
# 3. Prepare labels and values.
# 4. Plot pie chart:
#    Labels -> Bedroom Categories
#    Values -> Number of Houses
# 5. Add percentage labels using autopct.
# 6. Save the graph.
# ================================================================

# Count houses per Bedroom category

bedroom_distribution = data['bedrooms'].value_counts()

print("\nHouses per Bedroom Category:")
print(bedroom_distribution)

# Select top 5 categories

top_5 = bedroom_distribution.head(5)

print("\nTop 5 Bedroom Categories:")
print(top_5)

# Prepare labels and values

labels = top_5.index.astype(str)
values = top_5.values

# Plot pie chart

plt.figure(figsize=(8, 8))

plt.pie(
    values,
    labels=labels,
    autopct='%1.1f%%',
    startangle=90
)

plt.title("Distribution of Houses by Bedrooms")

plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "bedroom_distribution.png")
)

plt.show()
plt.close()

# Find bedroom category with most houses
print(
    "\nBedroom Category with Most Houses:",
    bedroom_distribution.idxmax()
)

# ================================================================
# SCENARIO 5: ADVANCED ANALYSIS
# ================================================================

# 1. Create a new column:
#    Price_Category:
#    Price >= 1000000 -> Luxury
#    500000 <= Price < 1000000 -> Mid Range
#    Price < 500000 -> Affordable
#
# 2. Use NumPy to:
#    Calculate price differences using np.diff().
#
# 3. Plot trend of:
#    Prices of all houses.
#
# 4. Stacked Bar Chart:
#    Show count of Price_Category per Bedroom.
#
# 5. Histogram:
#    Plot distribution of House Prices.
# ================================================================

# PART 1: FEATURE ENGINEERING

# Create Price_Category column
conditions = [
    data['price'] >= 1000000,
    (data['price'] >= 500000) & (data['price'] < 1000000),
    data['price'] < 500000
]

categories = [
    'Luxury',
    'Mid Range',
    'Affordable'
]

data['Price_Category'] = np.select(
    conditions,
    categories,
    default='Affordable'
)


print("\nPrice Categories:")
print(data['Price_Category'].value_counts())

# Display price category

print("\nPrice Category Details:")
print(data[['price', 'Price_Category']].head())


# PART 2: NUMPY ANALYSIS


# Convert Price into NumPy array

prices = data['price'].to_numpy()


# Calculate price differences

differences = np.diff(prices)


print("\nFirst 10 Price Differences:")
print(np.round(differences[:10], 2))


if len(differences) > 0:

    print(
        "\nBiggest Price Increase:",
        round(differences.max(), 2)
    )

    print(
        "Biggest Price Decrease:",
        round(differences.min(), 2)
    )

    print(
        "Average Absolute Price Change:",
        round(np.abs(differences).mean(), 2)
    )


# PART 3: VISUALIZATIONS


# 1. LINE GRAPH: PRICE TREND

plt.figure(figsize=(10, 5))

plt.plot(
    np.arange(len(prices)),
    prices,
    color='green'
)

plt.title("Price Trend of All Houses")
plt.xlabel("House Index")
plt.ylabel("House Price")

plt.grid(True)
plt.tight_layout()


# Save graph

plt.savefig(
    os.path.join(output_folder, "price_trend.png")
)

plt.show()
plt.close()


# 2. STACKED BAR CHART: PRICE CATEGORY PER BEDROOM


category_counts = pd.crosstab(
    data['bedrooms'],
    data['Price_Category']
)


# Ensure consistent category order

category_counts = category_counts.reindex(
    columns=['Affordable', 'Mid Range', 'Luxury'],
    fill_value=0
)


# Plot stacked bar chart

category_counts.plot(
    kind='bar',
    stacked=True,
    figsize=(12, 6),
    color=['skyblue', 'orange', 'green']
)

plt.title("Price Category Distribution per Bedroom")
plt.xlabel("Number of Bedrooms")
plt.ylabel("Number of Houses")

plt.xticks(rotation=45)
plt.legend(title="Price Category")

plt.tight_layout()


# Save graph

plt.savefig(
    os.path.join(output_folder, "price_category_stacked.png")
)

plt.show()
plt.close()


print("\nPrice Category per Bedroom:")
print(category_counts)


# 3. HISTOGRAM: HOUSE PRICE DISTRIBUTION


plt.figure(figsize=(10, 5))

plt.hist(
    prices,
    bins=30,
    color='purple',
    edgecolor='black'
)

plt.title("Distribution of House Prices")
plt.xlabel("House Price")
plt.ylabel("Frequency")

plt.grid(axis='y', alpha=0.3)
plt.tight_layout()


# Save graph

plt.savefig(
    os.path.join(output_folder, "price_histogram.png")
)

plt.show()
plt.close()


# ================================================================
# PART 6: FINAL PROJECT INSIGHTS
# ================================================================


print("\n====================================")
print("          PROJECT INSIGHTS")
print("====================================")


# 1. Bedroom category with highest average house price

average_by_bedroom = data.groupby('bedrooms')['price'].mean()

max_by_bedroom = data.groupby('bedrooms')['price'].max()


print("\nAverage House Price per Bedroom:")
print(average_by_bedroom.round(2))


print("\nMaximum House Price per Bedroom:")
print(max_by_bedroom)


print(
    "\nBedroom Category with Highest Average Price:",
    average_by_bedroom.idxmax()
)

print(
    "Highest Average House Price:",
    round(average_by_bedroom.max(), 2)
)


# Find most expensive house

most_expensive = data.loc[data['price'].idxmax()]

print("\nMost Expensive House:")

print("House ID:", most_expensive['id'])
print("Price:", most_expensive['price'])
print("Bedrooms:", most_expensive['bedrooms'])
print("Bathrooms:", most_expensive['bathrooms'])
print("Living Area:", most_expensive['sqft_living'])


# 2. Most common Price Category

common_category = data['Price_Category'].value_counts()


print("\nPrice Category Distribution:")
print(common_category)


if not common_category.empty:

    print(
        "\nMost Common Price Category:",
        common_category.index[0]
    )

    print(
        "Number of Houses:",
        common_category.iloc[0]
    )

    print(
        "Percentage:",
        round(
            common_category.iloc[0] / len(data) * 100,
            1
        ),
        "%"
    )


# 3. House Price Distribution Analysis


mean_price = prices.mean()
median_price = np.median(prices)
std_price = prices.std()

skewness = data['price'].skew()


print("\nHouse Price Distribution Statistics:")

print(f"Mean Price: {mean_price:.2f}")
print(f"Median Price: {median_price:.2f}")
print(f"Standard Deviation: {std_price:.2f}")

print(f"Minimum Price: {prices.min():.2f}")
print(f"Maximum Price: {prices.max():.2f}")

print(f"Skewness: {skewness:.2f}")


# Calculate percentage of houses below $500,000

below_500000 = (prices < 500000).mean() * 100

print(
    f"Percentage of Houses Below $500,000: "
    f"{below_500000:.1f}%"
)


# Distribution interpretation

if pd.isna(skewness):

    print("Pattern: Skewness cannot be determined.")

elif skewness > 0.5:

    print("Pattern: RIGHT-SKEWED distribution.")

elif skewness < -0.5:

    print("Pattern: LEFT-SKEWED distribution.")

else:

    print("Pattern: APPROXIMATELY SYMMETRIC distribution.")


# ================================================================
# PROJECT COMPLETED
# ================================================================


print("\n====================================")
print("       PROJECT COMPLETED!")
print("====================================")

print("\nAll graphs saved successfully in:")
print(os.path.abspath(output_folder))

print("\nTotal Graphs Generated: 6")
