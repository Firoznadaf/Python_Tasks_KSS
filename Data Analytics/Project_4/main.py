# =====================================================================================
# PROJECT TITLE : HOUSE SALES ANALYSIS
# =====================================================================================
# DATASET       : kc_house_data.csv (King County house sales)
#                 Important columns: id, price, bedrooms, bathrooms, sqft_living
#
# TOOLS USED    : Pandas     -> loading, cleaning, filtering, grouping, value counts,
#                               feature engineering (Price Category)
#                 NumPy      -> array conversion, np.diff, np.select, statistics
#                 Matplotlib -> line graphs, bar chart, pie chart, stacked bar chart,
#                               histogram (all saved as PNG files)
#
# PROJECT GOAL  : To analyze house sales data and understand the factors that affect
#                 house prices, such as size and number of rooms, and to find patterns
#                 and trends using analysis and visualization.
#
# QUESTIONS     : 1. Which bedroom category has the most expensive houses?
#                 2. Which price category is the most common?
#                 3. What is the distribution pattern of house prices?
#
# HOW TO RUN    : Keep main.py and kc_house_data.csv in the same folder, then run:
#                 python main.py
#
# OUTPUT        : 6 graphs are saved in the "pictorial_analysis" folder.
# =====================================================================================


# =====================================================================================
# IMPORT LIBRARIES
# =====================================================================================

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# =====================================================================================
# PROJECT SETUP
# =====================================================================================

# Folder where main.py is kept
project_folder = os.path.dirname(os.path.abspath(__file__))

# Folder to save all graphs
output_folder = os.path.join(project_folder, "pictorial_analysis")
os.makedirs(output_folder, exist_ok=True)


def print_heading(title):
    """Print a clear section heading in the output."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def save_graph(filename):
    """Save the current graph into the output folder, show it, then close it."""
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, filename), dpi=150)
    plt.show()
    plt.close()
    print(f"Graph saved: {filename}")


# =====================================================================================
# SCENARIO 1: DATA LOADING & BASIC CLEANING
# =====================================================================================
# Task 1: Load the kc_house_data dataset using Pandas.
# Task 2: Display the first 5 rows (head()) and column names.
# Task 3: Check for missing values in: bedrooms, bathrooms, sqft_living & price.
# Task 4: Handle missing values:
#         bedrooms    -> use Mode
#         bathrooms   -> use Mean
#         sqft_living -> use Mean
#         price       -> use Mean
# Task 5: Convert these columns to numeric if required:
#         bedrooms, bathrooms, sqft_living & price.
# =====================================================================================

print_heading("SCENARIO 1: DATA LOADING & BASIC CLEANING")

# Task 1: Load dataset
data = pd.read_csv(os.path.join(project_folder, "kc_house_data.csv"))

# Validate dataset
required_columns = ['id', 'price', 'bedrooms', 'bathrooms', 'sqft_living']

missing_columns = [col for col in required_columns if col not in data.columns]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

if data.empty:
    raise ValueError("Dataset is empty.")

# Task 2: First 5 rows and column names
print("\nFirst 5 Rows:")
print(data.head())

print(f"\n[{data.shape[0]} rows x {data.shape[1]} columns]")

print("\nColumn Names:")
print(data.columns)

# Task 3: Missing values before filling
check_columns = ['bedrooms', 'bathrooms', 'sqft_living', 'price']

print("\nMissing Values Before Filling:")
print(data[check_columns].isnull().sum())

# Task 5: Convert columns to numeric
# (done before filling, so any text values become NaN and get filled too)
for col in check_columns:
    data[col] = pd.to_numeric(data[col], errors='coerce')

# Task 4: Fill missing values
for col in check_columns:
    if data[col].notna().sum() == 0:
        raise ValueError(f"No valid values in {col}")

data['bedrooms'] = data['bedrooms'].fillna(data['bedrooms'].mode()[0])
data['bathrooms'] = data['bathrooms'].fillna(data['bathrooms'].mean())
data['sqft_living'] = data['sqft_living'].fillna(data['sqft_living'].mean())
data['price'] = data['price'].fillna(data['price'].mean())

# Missing values after filling
print("\nMissing Values After Filling:")
print(data[check_columns].isnull().sum())

print("\nData Types (after conversion):")
print(data[check_columns].dtypes)

print("\nData Cleaning Completed! Dataset is ready for analysis.")


# =====================================================================================
# SCENARIO 2: LINE GRAPH (PRICE TREND)                                        (EASY)
# =====================================================================================
# Task 1: Select id & price.
# Task 2: Take the first 10 rows only.
# Task 3: Convert the price into a NumPy array.
# Task 4: Plot a line graph: X-axis -> Index [0-9], Y-axis -> Price.
# Task 5: Add the title and labels.
# Task 6: Save the graph: plt.savefig("house_prices_line.png")
# =====================================================================================

print_heading("SCENARIO 2: LINE GRAPH (PRICE TREND)")

# Task 1 & 2: Select columns and first 10 rows
first_ten = data[['id', 'price']].head(10)

print("\nFirst 10 Houses:")
print(first_ten)

# Task 3: NumPy array
prices_ten = first_ten['price'].to_numpy()

print("\nNumPy Price Array:")
print(prices_ten)

# Task 4, 5, 6: Line graph
plt.figure(figsize=(10, 5))
plt.plot(np.arange(len(prices_ten)), prices_ten, marker='o')
plt.title("House Prices - First 10 Houses")
plt.xlabel("Index")
plt.ylabel("Price")
plt.xticks(np.arange(len(prices_ten)))
plt.grid(True)
save_graph("house_prices_line.png")

# Results
highest_i = np.argmax(prices_ten)
lowest_i = np.argmin(prices_ten)

print(f"\nHighest Priced House : id {first_ten['id'].iloc[highest_i]} "
      f"-> ${prices_ten[highest_i]:,.0f} (index {highest_i})")
print(f"Lowest Priced House  : id {first_ten['id'].iloc[lowest_i]} "
      f"-> ${prices_ten[lowest_i]:,.0f} (index {lowest_i})")


# =====================================================================================
# SCENARIO 3: FILTERING + BAR CHART                                    
# =====================================================================================
# Task 1: Filter houses where price > 1000000.
# Task 2: Count the number of houses per bedrooms.
# Task 3: Select top bedroom categories.
# Task 4: Convert results to NumPy arrays.
# Task 5: Plot a bar chart: X-axis -> Bedrooms, Y-axis -> Count.
# Task 6: Rotate labels if needed.
# Task 7: Save graph: plt.savefig("expensive_houses_bar.png")
# =====================================================================================

print_heading("SCENARIO 3: FILTERING + BAR CHART (PRICE > $1,000,000)")

# Task 1: Filter expensive houses
expensive_houses = data[data['price'] > 1000000]

print(f"\nTotal Houses     : {len(data)}")
print(f"Expensive Houses : {len(expensive_houses)} "
      f"({len(expensive_houses) / len(data) * 100:.1f}%)")

# Task 2: Count expensive houses per bedrooms
expensive_by_bedroom = expensive_houses['bedrooms'].value_counts()

# Task 3: Top 10 bedroom categories (sorted by number of bedrooms)
top_bedrooms = expensive_by_bedroom.head(10).sort_index()

print("\nExpensive Houses by Bedrooms:")
print(top_bedrooms)

# Task 4: NumPy arrays
bedroom_labels = top_bedrooms.index.to_numpy().astype(int).astype(str)
bedroom_counts = top_bedrooms.to_numpy()

# Task 5, 6, 7: Bar chart
plt.figure(figsize=(10, 5))
plt.bar(bedroom_labels, bedroom_counts)
plt.title("Expensive Houses by Bedrooms")
plt.xlabel("Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(rotation=45)
save_graph("expensive_houses_bar.png")

# Results
top_bedroom = expensive_by_bedroom.idxmax()

print(f"\nMost common bedroom count among expensive houses: {int(top_bedroom)} bedrooms "
      f"({expensive_by_bedroom.max()} houses, "
      f"{expensive_by_bedroom.max() / len(expensive_houses) * 100:.1f}%)")


# =====================================================================================
# SCENARIO 4: PIE CHART (BEDROOM DISTRIBUTION) + SAVE                   
# =====================================================================================
# Task 1: Count the number of houses by bedrooms.
# Task 2: Select the top 5 bedroom categories.
# Task 3: Prepare labels and values.
# Task 4: Plot a pie chart.
# Task 5: Add percentage labels using autopct (e.g., '%.1f%%').
# Task 6: Save the graph: plt.savefig("bedroom_distribution.png")
# =====================================================================================

print_heading("SCENARIO 4: PIE CHART (BEDROOM DISTRIBUTION)")

# Task 1: Count houses by bedrooms
bedroom_distribution = data['bedrooms'].value_counts()

print("\nHouses per Bedroom Category:")
print(bedroom_distribution)

# Task 2: Top 5 categories
top_5 = bedroom_distribution.head(5)

# Task 3: Labels and values
pie_labels = top_5.index.astype(int).astype(str)
pie_values = top_5.to_numpy()

# Task 4, 5, 6: Pie chart
plt.figure(figsize=(8, 8))
plt.pie(pie_values, labels=pie_labels, autopct='%.1f%%', startangle=90)
plt.title("Top 5 Bedroom Categories Distribution")
save_graph("bedroom_distribution.png")

# Results (share within the top 5, same as the pie chart)
print("\nTop 5 Bedroom Categories (share of pie):")
for label, value in zip(pie_labels, pie_values):
    print(f"{label} bedrooms: {value} houses ({value / pie_values.sum() * 100:.1f}%)")

three_four_share = top_5.reindex([3, 4], fill_value=0).sum() / pie_values.sum() * 100

print(f"\nMost common bedroom category : {int(bedroom_distribution.idxmax())} bedrooms")
print(f"3 + 4 bedroom houses share   : {three_four_share:.1f}% of the top 5")
print(f"Smallest slice in top 5      : {pie_labels[-1]} bedrooms "
      f"({pie_values[-1] / pie_values.sum() * 100:.1f}%)")


# =====================================================================================
# SCENARIO 5: ADVANCED ANALYSIS + MULTIPLE GRAPHS                           
# =====================================================================================
# Task 1: Feature creation - new column Price Category:
#         price >= 1000000     -> "Luxury"
#         500000 - 999999      -> "Mid Range"
#         price < 500000       -> "Affordable"
# Task 2: Convert the price column to a NumPy array and
#         calculate price differences using np.diff().
# Task 3: Visualizations:
#         Fig 5.1 -> Line graph: price trend of all houses
#         Fig 5.2 -> Stacked bar chart: price category per bedroom
#         Fig 5.3 -> Histogram: distribution of house prices
# Task 4/5: Save all graphs:
#         plt.savefig("price_trend.png")
#         plt.savefig("price_category_stacked.png")
#         plt.savefig("price_histogram.png")
# Task 6: Identify:
#         1. Which bedroom category has the most expensive houses?
#         2. Which price category is most common?
#         3. What is the distribution pattern of house prices?
#            (Right-skewed? Normal? Concentrated in a lower price range?)
# =====================================================================================

print_heading("SCENARIO 5: ADVANCED ANALYSIS + MULTIPLE GRAPHS")

# Task 1: Feature creation
price_conditions = [
    data['price'] >= 1000000,
    (data['price'] >= 500000) & (data['price'] < 1000000),
    data['price'] < 500000
]
price_categories = ['Luxury', 'Mid Range', 'Affordable']

data['Price_Category'] = np.select(price_conditions, price_categories, default='Affordable')

print("\nPrice Category Details:")
print(data[['price', 'Price_Category']].head())

# Task 2: NumPy array and np.diff
prices = data['price'].to_numpy()
differences = np.diff(prices)

print("\nFirst 10 Price Differences (np.diff):")
print(np.round(differences[:10], 2))

print(f"\nBiggest Price Increase (row to row) : ${differences.max():,.0f}")
print(f"Biggest Price Decrease (row to row) : ${differences.min():,.0f}")
print(f"Average Absolute Price Change       : ${np.abs(differences).mean():,.0f}")

# Task 3 & 4: Fig 5.1 - House price trend
plt.figure(figsize=(12, 5))
plt.plot(np.arange(len(prices)), prices, linewidth=0.8)
plt.title("Price Trend of All Houses")
plt.xlabel("House Index")
plt.ylabel("Price")
plt.grid(True)
save_graph("price_trend.png")

# Task 3 & 4: Fig 5.2 - Price category distribution by bedrooms (stacked bar)
category_counts = pd.crosstab(data['bedrooms'].astype(int), data['Price_Category'])
category_counts = category_counts.reindex(
    columns=['Affordable', 'Luxury', 'Mid Range'], fill_value=0
)

category_counts.plot(kind='bar', stacked=True, figsize=(12, 6))
plt.title("Price Category per Bedroom")
plt.xlabel("Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(rotation=0)
plt.legend(title="Price Category")
save_graph("price_category_stacked.png")

print("\nPrice Category per Bedroom:")
print(category_counts)

# Task 3 & 4: Fig 5.3 - Price distribution (histogram)
plt.figure(figsize=(10, 5))
plt.hist(prices, bins=30, edgecolor='black')
plt.title("Distribution of House Prices")
plt.xlabel("House Price")
plt.ylabel("Frequency")
plt.grid(axis='y', alpha=0.3)
save_graph("price_histogram.png")


# Task 6: Identify the answers
print_heading("SCENARIO 5 - ANSWERS")

# Question 1: Bedroom category with the most expensive houses
average_by_bedroom = data.groupby('bedrooms')['price'].mean()
luxury_by_bedroom = category_counts['Luxury']
luxury_share = (category_counts['Luxury'] / category_counts.sum(axis=1) * 100).round(1)

print("\n1. Which bedroom category has the most expensive houses?")
print(f"   Most luxury houses (count)  : {luxury_by_bedroom.idxmax()} bedrooms "
      f"({luxury_by_bedroom.max()} luxury houses)")
print(f"   Highest average price       : {int(average_by_bedroom.idxmax())} bedrooms "
      f"(${average_by_bedroom.max():,.0f})")
print("   Luxury share per bedroom count (%):")
print(luxury_share.to_string())

most_expensive = data.loc[data['price'].idxmax()]
print(f"   Most expensive house        : id {most_expensive['id']}, "
      f"${most_expensive['price']:,.0f}, {int(most_expensive['bedrooms'])} bedrooms, "
      f"{most_expensive['bathrooms']} bathrooms, {most_expensive['sqft_living']:,.0f} sqft")

# Question 2: Most common price category
category_distribution = data['Price_Category'].value_counts()

print("\n2. Which price category is most common?")
for name, count in category_distribution.items():
    print(f"   {name:10s}: {count} houses ({count / len(data) * 100:.1f}%)")
print(f"   Most common: {category_distribution.idxmax()}")

# Question 3: Distribution pattern of house prices
mean_price = prices.mean()
median_price = np.median(prices)
skewness = data['price'].skew()
below_500000 = (prices < 500000).mean() * 100

print("\n3. What is the distribution pattern of house prices?")
print(f"   Mean price          : ${mean_price:,.0f}")
print(f"   Median price        : ${median_price:,.0f}")
print(f"   Standard deviation  : ${prices.std():,.0f}")
print(f"   Minimum price       : ${prices.min():,.0f}")
print(f"   Maximum price       : ${prices.max():,.0f}")
print(f"   Skewness            : {skewness:.2f}")
print(f"   Houses below $500K  : {below_500000:.1f}%")

if skewness > 0.5:
    print("   Pattern: RIGHT-SKEWED - most prices are concentrated in the lower range,")
    print("            with a few very expensive houses (outliers).")
elif skewness < -0.5:
    print("   Pattern: LEFT-SKEWED distribution.")
else:
    print("   Pattern: APPROXIMATELY NORMAL (symmetric) distribution.")


# =====================================================================================
# FINAL CONCLUSION
# =====================================================================================

print_heading("FINAL CONCLUSION")

print(f"Dataset size            : {len(data)} houses, no missing values after cleaning")
print(f"Expensive houses (> $1M): {len(expensive_houses)} "
      f"({len(expensive_houses) / len(data) * 100:.1f}%)")
print(f"Top bedroom (expensive) : {int(top_bedroom)} bedrooms")
print(f"Most common bedrooms    : {int(bedroom_distribution.idxmax())} bedrooms")
print(f"Most common category    : {category_distribution.idxmax()}")
print(f"Price distribution      : mean ${mean_price:,.0f} > median ${median_price:,.0f}, "
      f"skewness {skewness:.2f}")
print("House prices are mostly concentrated in the lower and mid ranges,")
print("while luxury houses are fewer in number.")


# =====================================================================================
# PROJECT COMPLETED
# =====================================================================================

print_heading("PROJECT COMPLETED!")

print("All graphs saved in:", os.path.abspath(output_folder))
print("Total Graphs Generated: 6")