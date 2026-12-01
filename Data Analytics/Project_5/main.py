# =====================================================================================
# PROJECT TITLE : CAR DATA ANALYSIS
# =====================================================================================
#
# DATASET       : cardata.csv (301 used cars, model years 2003 to 2018)
#                 Columns: Car_Name, Year, Selling_Price, Present_Price, Kms_Driven,
#                          Fuel_Type, Seller_Type, Transmission, Owner
#                 All prices are in Lakhs.
#
# TOOLS USED    : Pandas     -> loading, cleaning, filtering, grouping, feature engineering
#                 NumPy      -> min/max/mean, np.diff, np.corrcoef, np.select, np.argmax
#                 Matplotlib -> line graph, bar charts, pie charts, scatter plot, histograms
#
# PROJECT GOAL  : To understand how used car prices depend on fuel type, original
#                 price, age, mileage, transmission and seller type, and to uncover
#                 pricing patterns in the data.
#
# HOW TO RUN    : Keep main.py and cardata.csv in the same folder, then run:
#                 python main.py
#
# OUTPUT        : 11 graphs are saved in the "graphs" folder.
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
output_folder = os.path.join(project_folder, "graphs")
os.makedirs(output_folder, exist_ok=True)


def print_heading(title):
    """Print a clear section heading in the output."""
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def save_graph(filename):
    """Save the current graph into the graphs folder, show it, then close it."""
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, filename), dpi=150)
    plt.show()
    plt.close()
    print(f"Graph saved: {filename}")


# =====================================================================================
# SCENARIO 1: DATA LOADING & BASIC CLEANING                                   
# =====================================================================================
# Task 1: Load the dataset using Pandas.
# Task 2: Display the first 5 rows, last 5 rows, column names and shape.
# Task 3: Check the data types of all columns.
# Task 4: Check missing values in Selling_Price, Present_Price, Kms_Driven, Fuel_Type.
# Task 5: Fill missing values: Selling_Price, Present_Price, Kms_Driven -> Mean
#                              Fuel_Type -> Mode
# Task 6: Convert Selling_Price, Present_Price, Kms_Driven and Year to numeric types.
# Task 7: Convert Selling_Price and Kms_Driven into NumPy arrays.
# Task 8: Use NumPy to calculate the minimum, maximum and average selling price.
# =====================================================================================

print_heading("SCENARIO 1: DATA LOADING & BASIC CLEANING")

# Task 1: Load dataset
data = pd.read_csv(os.path.join(project_folder, "cardata.csv"))

# Validate dataset
required_columns = [
    'Car_Name', 'Year', 'Selling_Price', 'Present_Price', 'Kms_Driven',
    'Fuel_Type', 'Seller_Type', 'Transmission', 'Owner'
]

missing_columns = [col for col in required_columns if col not in data.columns]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

if data.empty:
    raise ValueError("Dataset is empty.")

# Task 2: First rows, last rows, columns, shape
print("\nFirst 5 Rows:")
print(data.head())

print("\nLast 5 Rows:")
print(data.tail())

print("\nColumn Names:", data.columns.tolist())
print(f"Shape: {data.shape[0]} rows x {data.shape[1]} columns")

# Task 3: Data types
print("\nData Types:")
print(data.dtypes)

# Task 4: Missing values before cleaning
check_columns = ['Selling_Price', 'Present_Price', 'Kms_Driven', 'Fuel_Type']
missing_before = data[check_columns].isnull().sum()

# Task 6: Convert to numeric types
for col in ['Selling_Price', 'Present_Price', 'Kms_Driven', 'Year']:
    data[col] = pd.to_numeric(data[col], errors='coerce')

# Task 5: Fill missing values
for col in ['Selling_Price', 'Present_Price', 'Kms_Driven']:
    if data[col].notna().sum() == 0:
        raise ValueError(f"No valid values in {col}")
    data[col] = data[col].fillna(data[col].mean())

if data['Fuel_Type'].notna().sum() == 0:
    raise ValueError("No valid Fuel_Type values")

data['Fuel_Type'] = data['Fuel_Type'].fillna(data['Fuel_Type'].mode()[0])

missing_after = data[check_columns].isnull().sum()

print("\nMissing Values:")
print(pd.DataFrame({
    'Missing (Before)': missing_before,
    'Missing (After)': missing_after
}))

# Task 7: NumPy arrays
selling_prices = data['Selling_Price'].to_numpy()
kms_driven = data['Kms_Driven'].to_numpy()

# Task 8: NumPy statistics
print("\nNumPy Statistics (Selling Price):")
print(f"Minimum : {np.min(selling_prices):.2f} Lakhs")
print(f"Maximum : {np.max(selling_prices):.2f} Lakhs")
print(f"Average : {np.mean(selling_prices):.2f} Lakhs")


# =====================================================================================
# SCENARIO 2: SELLING PRICE TREND (LINE GRAPH) + SAVE                         (EASY)
# =====================================================================================
# Task 1: Select Car_Name and Selling_Price.
# Task 2: Take the first 10 rows only using Pandas.
# Task 3: Convert Selling_Price into a NumPy array.
# Task 4: Plot a line graph: X-axis -> Row Index (0-9), Y-axis -> Selling Price.
# Task 5: Add title, axis labels and markers.
# Task 6: Save the graph with a suitable filename.
# =====================================================================================

print_heading("SCENARIO 2: SELLING PRICE TREND (LINE GRAPH)")

# Task 1 & 2: Select columns and first 10 rows
first_ten = data[['Car_Name', 'Selling_Price']].head(10)
print(first_ten)

# Task 3: NumPy array
prices_ten = first_ten['Selling_Price'].to_numpy()

# Task 4, 5, 6: Line graph
plt.figure(figsize=(10, 5))
plt.plot(np.arange(len(prices_ten)), prices_ten, marker='o', color='darkblue')
plt.title("Selling Price Trend for First 10 Cars")
plt.xlabel("Row Index (0-9)")
plt.ylabel("Selling Price (in Lakhs)")
plt.xticks(np.arange(len(prices_ten)))
plt.grid(True)
save_graph("scenario2_selling_price_trend.png")

# Results
peak_i = np.argmax(prices_ten)
dip_i = np.argmin(prices_ten)

print(f"\nPeak : {first_ten['Car_Name'].iloc[peak_i]} at {prices_ten[peak_i]} Lakhs (index {peak_i})")
print(f"Dip  : {first_ten['Car_Name'].iloc[dip_i]} at {prices_ten[dip_i]} Lakhs (index {dip_i})")

print("\nSame model, different prices (first 10 cars):")
print(first_ten.groupby('Car_Name')['Selling_Price'].agg(['count', 'min', 'max']))


# =====================================================================================
# SCENARIO 3: EXPENSIVE CARS (FILTERING + BAR CHART)                        (MEDIUM)
# =====================================================================================
# Task 1: Filter cars where Selling_Price > 10.
# Task 2: Group the filtered data by Fuel_Type.
# Task 3: Count the number of cars in each fuel type.
# Task 4: Convert fuel type labels and counts into NumPy arrays.
# Task 5: Plot a bar chart: X-axis -> Fuel Type, Y-axis -> Count of Expensive Cars.
# Task 6: Add title and axis labels.
# Task 7: Save the graph.
# =====================================================================================

print_heading("SCENARIO 3: EXPENSIVE CARS (SELLING PRICE > 10 LAKHS)")

# Task 1: Filter
expensive_cars = data[data['Selling_Price'] > 10]

# Task 2 & 3: Group and count
expensive_by_fuel = expensive_cars.groupby('Fuel_Type').size()

# Task 4: NumPy arrays
fuel_labels = expensive_by_fuel.index.to_numpy().astype(str)
fuel_counts = expensive_by_fuel.to_numpy()

# Task 5, 6, 7: Bar chart
plt.figure(figsize=(8, 5))
plt.bar(fuel_labels, fuel_counts, color=['teal', 'orange', 'green'][:len(fuel_labels)])
plt.title("Expensive Cars (Selling Price > 10) by Fuel Type")
plt.xlabel("Fuel Type")
plt.ylabel("Count of Expensive Cars")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario3_expensive_cars_by_fuel.png")

# Results
print(f"\nExpensive cars: {len(expensive_cars)} of {len(data)} "
      f"({len(expensive_cars) / len(data) * 100:.1f}%)")

print("\nExpensive Cars by Fuel Type:")
for label, count in zip(fuel_labels, fuel_counts):
    print(f"{label:8s}: {count} cars ({count / len(expensive_cars) * 100:.0f}%)")


# =====================================================================================
# SCENARIO 4: FUEL TYPE DISTRIBUTION (PIE CHART)                            (MEDIUM)
# =====================================================================================
# Task 1: Count the number of cars in each Fuel_Type.
# Task 2: Select all categories.
# Task 3: Prepare labels and values.
# Task 4: Convert values into a NumPy array.
# Task 5: Plot a pie chart with percentage labels (autopct) and a title.
# Task 6: Save the graph.
# =====================================================================================

print_heading("SCENARIO 4: FUEL TYPE DISTRIBUTION (PIE CHART)")

# Task 1 & 2: Count all categories
fuel_distribution = data['Fuel_Type'].value_counts().sort_index()

# Task 3 & 4: Labels and NumPy values
pie_labels = fuel_distribution.index.astype(str)
pie_values = fuel_distribution.to_numpy()

# Task 5 & 6: Pie chart
plt.figure(figsize=(7, 7))
plt.pie(pie_values, labels=pie_labels, autopct='%1.1f%%', startangle=90,
        colors=['lightgreen', 'lightcoral', 'skyblue'])
plt.title("Overall Car Distribution by Fuel Type")
save_graph("scenario4_fuel_type_pie.png")

# Results
print("\nCars per Fuel Type:")
for label, value in zip(pie_labels, pie_values):
    print(f"{label:8s}: {value} cars ({value / len(data) * 100:.1f}%)")

print("\nMost Common Fuel Type:", fuel_distribution.idxmax())


# =====================================================================================
# SCENARIO 5: PRESENT PRICE vs SELLING PRICE (SCATTER PLOT)                 
# =====================================================================================
# Task 1: Select Present_Price and Selling_Price.
# Task 2: Remove missing values if any.
# Task 3: Take a smaller sample (first 100 rows) using Pandas.
# Task 4: Convert both columns into NumPy arrays.
# Task 5: Plot a scatter plot: X-axis -> Present_Price, Y-axis -> Selling_Price.
# Task 6: Add title and axis labels.
# Task 7: Observe whether there is a positive relationship (np.corrcoef).
# Task 8: Save the graph.
# =====================================================================================

print_heading("SCENARIO 5: PRESENT PRICE vs SELLING PRICE (SCATTER PLOT)")

# Task 1 & 2: Select columns and remove missing values
price_data = data[['Present_Price', 'Selling_Price']].dropna()

# Task 3: First 100 rows
sample_100 = price_data.head(100)

# Task 4: NumPy arrays
present_sample = sample_100['Present_Price'].to_numpy()
selling_sample = sample_100['Selling_Price'].to_numpy()

# Task 5, 6, 8: Scatter plot
plt.figure(figsize=(9, 6))
plt.scatter(present_sample, selling_sample, color='forestgreen',
            edgecolors='black', alpha=0.8)
plt.title("Present Price vs Selling Price (First 100 Cars)")
plt.xlabel("Present Price (in Lakhs)")
plt.ylabel("Selling Price (in Lakhs)")
plt.grid(True, linestyle='--', alpha=0.6)
save_graph("scenario5_present_vs_selling_scatter.png")

# Task 7: Correlation
corr_sample = np.corrcoef(present_sample, selling_sample)[0, 1]
corr_all = np.corrcoef(price_data['Present_Price'], price_data['Selling_Price'])[0, 1]

print(f"\nCorrelation (100-car sample) : {corr_sample:.2f}")
print(f"Correlation (all {len(price_data)} cars)  : {corr_all:.2f}")

if corr_sample > 0.7:
    print("Relationship: STRONG POSITIVE")
elif corr_sample > 0.3:
    print("Relationship: MODERATE POSITIVE")
elif corr_sample > 0:
    print("Relationship: WEAK POSITIVE")
else:
    print("Relationship: NO POSITIVE RELATIONSHIP")


# =====================================================================================
# SCENARIO 6: CAR AGE CATEGORY ANALYSIS + BAR CHART                         
# =====================================================================================
# Task 1: Create a new column Car Age Category using np.select:
#         Year >= 2015 -> New | 2010 to 2014 -> Medium | Year < 2010 -> Old
# Task 2: Count the number of cars in each category.
# Task 3: Convert category names and counts into NumPy arrays.
# Task 4: Plot a bar chart: X-axis -> Car Age Category, Y-axis -> Count.
# Task 5: Add title and labels, and save the graph.
# =====================================================================================

print_heading("SCENARIO 6: CAR AGE CATEGORY ANALYSIS")

# Task 1: Feature engineering
age_conditions = [
    data['Year'] >= 2015,
    (data['Year'] >= 2010) & (data['Year'] <= 2014),
    data['Year'] < 2010
]
age_categories = ['New', 'Medium', 'Old']

data['Car_Age_Category'] = np.select(age_conditions, age_categories, default='Old')

# Task 2: Count (fixed order)
age_counts = data['Car_Age_Category'].value_counts().reindex(age_categories, fill_value=0)

# Task 3: NumPy arrays
age_names = age_counts.index.to_numpy()
age_values = age_counts.to_numpy()

# Task 4 & 5: Bar chart
plt.figure(figsize=(8, 5))
plt.bar(age_names, age_values, color=['mediumseagreen', 'gold', 'salmon'], width=0.5)
plt.title("Number of Cars by Age Category")
plt.xlabel("Car Age Category")
plt.ylabel("Number of Cars")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario6_car_age_category.png")

# Results
avg_price_by_age = data.groupby('Car_Age_Category')['Selling_Price'].mean().reindex(age_categories)

print("\nCategory | Cars | Share  | Avg Selling Price")
for name, count in zip(age_names, age_values):
    print(f"{name:8s} | {count:4d} | {count / len(data) * 100:5.1f}% | "
          f"{avg_price_by_age[name]:.2f} Lakhs")


# =====================================================================================
# SCENARIO 7: KMS DRIVEN DISTRIBUTION (HISTOGRAM)                           
# =====================================================================================
# Task 1: Select Kms_Driven and convert it into a NumPy array.
# Task 2: Plot a histogram: X-axis -> Kms Driven, Y-axis -> Frequency.
# Task 3: Choose a suitable number of bins (20), add title and labels, save the graph.
# Task 4: Observe whether most cars have lower or higher mileage.
# =====================================================================================

print_heading("SCENARIO 7: KMS DRIVEN DISTRIBUTION (HISTOGRAM)")

# Task 1: Already converted in Scenario 1 -> kms_driven

# Task 2 & 3: Histogram
plt.figure(figsize=(10, 5))
plt.hist(kms_driven, bins=20, color='steelblue', edgecolor='black')
plt.title("Distribution of Kilometers Driven")
plt.xlabel("Kms Driven")
plt.ylabel("Frequency (Number of Cars)")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario7_kms_driven_histogram.png")

# Task 4: Observation
under_60000 = np.sum(kms_driven < 60000)

print(f"\nMedian Kms Driven : {np.median(kms_driven):,.0f} km")
print(f"Mean Kms Driven   : {np.mean(kms_driven):,.0f} km")
print(f"Maximum Kms Driven: {np.max(kms_driven):,.0f} km")
print(f"Cars under 60,000 km: {under_60000} of {len(kms_driven)} "
      f"({under_60000 / len(kms_driven) * 100:.1f}%)")

if np.mean(kms_driven) > np.median(kms_driven):
    print("Observation: Most cars have LOWER mileage (right-skewed distribution).")
else:
    print("Observation: Mileage is not right-skewed.")


# =====================================================================================
# SCENARIO 8: TRANSMISSION-WISE SELLING PRICE COMPARISON                    
# =====================================================================================
# Task 1: Group data by Transmission and calculate the average Selling_Price.
# Task 2: Convert transmission labels and average prices into NumPy arrays.
# Task 3: Plot a bar chart: X-axis -> Transmission, Y-axis -> Average Selling Price.
# Task 4: Add title and labels, and save the graph.
# =====================================================================================

print_heading("SCENARIO 8: TRANSMISSION-WISE SELLING PRICE COMPARISON")

# Task 1: Group and average
transmission_avg = data.groupby('Transmission')['Selling_Price'].mean()

# Task 2: NumPy arrays
trans_labels = transmission_avg.index.to_numpy().astype(str)
trans_values = transmission_avg.to_numpy()

# Task 3 & 4: Bar chart
plt.figure(figsize=(8, 5))
plt.bar(trans_labels, trans_values, color=['coral', 'slateblue'], width=0.5)
plt.title("Average Selling Price: Manual vs Automatic")
plt.xlabel("Transmission Type")
plt.ylabel("Average Selling Price (in Lakhs)")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario8_transmission_avg_price.png")

# Results
trans_count = data['Transmission'].value_counts()
trans_present_avg = data.groupby('Transmission')['Present_Price'].mean()

print("\nTransmission | Cars | Avg Selling Price | Avg Present Price")
for label in trans_labels:
    print(f"{label:12s} | {trans_count[label]:4d} | "
          f"{transmission_avg[label]:10.2f} Lakhs | {trans_present_avg[label]:10.2f} Lakhs")


# =====================================================================================
# SCENARIO 9: SELLER TYPE ANALYSIS (BAR CHART + PIE CHART)                 
# =====================================================================================
# Task 1: Count the number of cars by Seller_Type.
# Task 2: Convert results into NumPy arrays.
# Task 3: Plot a bar chart and a pie chart using Matplotlib.
# Task 4: Add labels and title.
# Task 5: Save both graphs.
# Task 6: Identify which seller type is more common.
# =====================================================================================

print_heading("SCENARIO 9: SELLER TYPE ANALYSIS")

# Task 1: Count
seller_counts = data['Seller_Type'].value_counts()

# Task 2: NumPy arrays
seller_labels = seller_counts.index.to_numpy().astype(str)
seller_values = seller_counts.to_numpy()

# Task 3, 4, 5: Bar chart
plt.figure(figsize=(8, 5))
plt.bar(seller_labels, seller_values, color=['dodgerblue', 'orange'], width=0.5)
plt.title("Number of Cars Sold by Seller Type (Bar Chart)")
plt.xlabel("Seller Type")
plt.ylabel("Number of Cars")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario9_seller_type_bar.png")

# Task 3, 4, 5: Pie chart
plt.figure(figsize=(7, 7))
plt.pie(seller_values, labels=seller_labels, autopct='%1.1f%%', startangle=90,
        colors=['dodgerblue', 'orange'])
plt.title("Share of Cars Sold by Seller Type (Pie Chart)")
save_graph("scenario9_seller_type_pie.png")

# Task 6: Most common seller type
print("\nCars by Seller Type:")
for label, value in zip(seller_labels, seller_values):
    print(f"{label:10s}: {value} cars ({value / len(data) * 100:.1f}%)")

print("\nMore Common Seller Type:", seller_labels[np.argmax(seller_values)])


# =====================================================================================
# SCENARIO 10: ADVANCED ANALYSIS + MULTIPLE GRAPHS                           
# =====================================================================================
# Task 1: Create a new column Price_Difference = Present_Price - Selling_Price.
# Task 2: Use np.diff() on Selling_Price and calculate the average, maximum and
#         minimum depreciation with NumPy.
# Task 3: Plot a line graph of Selling_Price for all cars.
# Task 4: Plot a bar chart of average Selling_Price by Fuel_Type.
# Task 5: Plot a histogram of the Selling_Price distribution.
# Task 6: Save all graphs.
# Task 7: Identify the final insights from the analysis.
# =====================================================================================

print_heading("SCENARIO 10: ADVANCED ANALYSIS")

# Task 1: Feature engineering
data['Price_Difference'] = data['Present_Price'] - data['Selling_Price']
depreciation = data['Price_Difference'].to_numpy()

# Task 2: np.diff and depreciation statistics
price_changes = np.diff(selling_prices)
max_dep_i = np.argmax(depreciation)

print("\nDepreciation (Lakhs):")
print(f"Average : {np.mean(depreciation):.2f}")
print(f"Maximum : {np.max(depreciation):.2f} "
      f"({data['Car_Name'].iloc[max_dep_i]}: "
      f"{data['Present_Price'].iloc[max_dep_i]:.2f} to "
      f"{data['Selling_Price'].iloc[max_dep_i]:.2f})")
print(f"Minimum : {np.min(depreciation):.2f}")

value_lost = depreciation.sum() / data['Present_Price'].sum() * 100
print(f"Share of total showroom value lost: {value_lost:.0f}%")

print("\nFirst 5 consecutive price changes (np.diff):", np.round(price_changes[:5], 2))
print(f"np.diff range: {price_changes.min():.1f} to {price_changes.max():.1f} Lakhs")

# Task 3 & 6: Fig 10.1 - Line graph of all cars
plt.figure(figsize=(12, 5))
plt.plot(np.arange(len(selling_prices)), selling_prices, color='darkblue', linewidth=1)
plt.title("Selling Price Trend Across All Cars")
plt.xlabel("Car Row Index")
plt.ylabel("Selling Price (in Lakhs)")
plt.grid(True, linestyle='--', alpha=0.6)
save_graph("scenario10_fig1_selling_price_all_cars.png")

# Task 4 & 6: Fig 10.2 - Average selling price by fuel type
fuel_avg = data.groupby('Fuel_Type')['Selling_Price'].mean()

plt.figure(figsize=(8, 5))
plt.bar(fuel_avg.index.to_numpy().astype(str), fuel_avg.to_numpy(),
        color=['teal', 'coral', 'gold'][:len(fuel_avg)], width=0.5)
plt.title("Average Selling Price by Fuel Type")
plt.xlabel("Fuel Type")
plt.ylabel("Average Selling Price (in Lakhs)")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario10_fig2_avg_price_by_fuel.png")

print("\nAverage Selling Price by Fuel Type (Lakhs):")
print(fuel_avg.round(2))

# Task 5 & 6: Fig 10.3 - Selling price histogram
plt.figure(figsize=(10, 5))
plt.hist(selling_prices, bins=20, color='mediumpurple', edgecolor='black')
plt.title("Distribution of Car Selling Prices")
plt.xlabel("Selling Price (in Lakhs)")
plt.ylabel("Frequency (Number of Cars)")
plt.grid(axis='y', linestyle='--', alpha=0.6)
save_graph("scenario10_fig3_selling_price_histogram.png")

# Task 7: Insights
below_10 = np.sum(selling_prices < 10)
year_corr = np.corrcoef(data['Year'], data['Selling_Price'])[0, 1]
skewness = data['Selling_Price'].skew()

print("\nInsights We have Got are:")
print(f"Highest avg price fuel type  : {fuel_avg.idxmax()} ({fuel_avg.max():.2f} Lakhs)")
print(f"Higher avg price transmission: {transmission_avg.idxmax()} ({transmission_avg.max():.2f} Lakhs)")
print(f"Price concentration          : {below_10} of {len(selling_prices)} cars "
      f"({below_10 / len(selling_prices) * 100:.1f}%) sell under 10 Lakhs")
print(f"Year vs price correlation    : {year_corr:.2f}")


# =====================================================================================
# FINAL CONCLUSION
# =====================================================================================

print_heading("FINAL CONCLUSION")

mean_price = np.mean(selling_prices)
median_price = np.median(selling_prices)

print(f"Dataset size              : {len(data)} cars, no missing values after cleaning")
print(f"Selling price range       : {np.min(selling_prices):.2f} to {np.max(selling_prices):.2f} Lakhs")
print(f"Mean vs Median price      : {mean_price:.2f} vs {median_price:.2f} Lakhs")
print(f"Price skewness            : {skewness:.2f}", end=" ")

if skewness > 0.5:
    print("(RIGHT-SKEWED)")
elif skewness < -0.5:
    print("(LEFT-SKEWED)")
else:
    print("(APPROXIMATELY SYMMETRIC)")

print(f"Most common fuel type     : {fuel_distribution.idxmax()} "
      f"({fuel_distribution.max() / len(data) * 100:.0f}% of cars)")
print(f"Expensive cars (> 10 L)   : {len(expensive_cars)}, of which "
      f"{expensive_by_fuel.get('Diesel', 0)} are Diesel")
print(f"Present price correlation : {corr_sample:.2f} (100-car sample), "
      f"{corr_all:.2f} (all cars)")
print(f"Year correlation          : {year_corr:.2f}")

if abs(corr_all) > abs(year_corr):
    print("Strongest predictor       : Present Price")
else:
    print("Strongest predictor       : Year")

print(f"Low-mileage cars          : {under_60000 / len(kms_driven) * 100:.1f}% under 60,000 km")
print(f"More common seller        : {seller_labels[np.argmax(seller_values)]} "
      f"({seller_values.max() / len(data) * 100:.1f}%)")


# =====================================================================================
# PROJECT COMPLETED
# =====================================================================================

print_heading("PROJECT COMPLETED!")

print("All graphs saved in:", os.path.abspath(output_folder))
print("Total Graphs Generated: 11")