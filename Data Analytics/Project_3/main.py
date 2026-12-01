
# =====================================================================================
# PROJECT TITLE: SCOTTISH HILLS DATA ANALYSIS
# =====================================================================================
# DATASET      : scottish_hills.csv (Hill Name, Height, Latitude, Longitude, ...)
# TOOLS USED   : Pandas (data analysis), NumPy (calculations), Matplotlib (graphs),
#                Seaborn (data visualization)
#
# STORY:
# Scotland is famous for its beautiful hills and mountain landscapes. Scottish hills
# vary in height, location, and geographical features. In this project, we explore
# Scottish hill data, clean missing values, analyze hill heights, compare different
# hill categories, and visualize geographical patterns.
#
# Finally, we answer three important questions:
#
# "Which Scottish hill is the highest?
#  Which hill category has the most hills?
#  What is the distribution pattern of hill heights?"
#
# HOW TO RUN : Keep this main.py file and the CSV dataset in the same folder, then
#              run: python main.py
#
# NOTE       : Graphs are saved in the current folder (and summary charts in the
#              "graphs" folder, if created below).
# =====================================================================================

# Import libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os


"""================================================================
SCENARIO 1: DATA LOADING & PREPROCESSING
===================================================================

1. Load the dataset using Pandas.
2. Display:
   First 5 rows (head())
   Last 5 rows (tail())
   Shape of dataset (rows and columns)
3. Check required columns.
4. Check for missing values in:
   Height, Latitude, Longitude
5. Handle missing values:
   Fill numeric column Height with mean
   Fill Latitude and Longitude with median
6. Create a new column:
   Region using Latitude and Longitude.
================================================================"""

# Load dataset
data = pd.read_csv(
    r"C:\Python\Data Analytics\Project_3\scottish_hills.csv"
)

# Display first 5 rows
print("\nFirst 5 rows:")
print(data.head())

# Display last 5 rows
print("\nLast 5 rows:")
print(data.tail())

# Display shape
print("\nDataset Shape:")
print(data.shape)

# Display column names
print("\nColumn Names:")
print(data.columns.tolist())

# Check required columns
required_columns = [
    'Hill Name', 'Height', 'Latitude',
    'Longitude', 'Osgrid'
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
print("\nMissing values before handling:")
print(
    data[['Height', 'Latitude', 'Longitude']].isnull().sum()
)

# Convert numeric columns
for col in ['Height', 'Latitude', 'Longitude']:
    data[col] = pd.to_numeric(
        data[col], errors='coerce'
    )

# Fill missing Height with mean
if data['Height'].notna().sum() == 0:
    raise ValueError("No valid Height values found.")

data['Height'] = data['Height'].fillna(
    data['Height'].mean()
)

# Fill missing Latitude and Longitude with median
for col in ['Latitude', 'Longitude']:

    if data[col].notna().sum() == 0:
        raise ValueError(f"No valid values in {col}.")

    data[col] = data[col].fillna(
        data[col].median()
    )

# Create Region using Latitude and Longitude
lat_middle = data['Latitude'].median()
lon_middle = data['Longitude'].median()

north_or_south = np.where(
    data['Latitude'] >= lat_middle,
    'North',
    'South'
)

east_or_west = np.where(
    data['Longitude'] >= lon_middle,
    'East',
    'West'
)

data['Region'] = (
    north_or_south + '-' + east_or_west
)

print("\nMissing values after handling:")
print(data.isnull().sum())

print("\nData types:")
print(data.dtypes)

print("\nData preprocessing completed!")

# Create folder to save graphs
output_folder = (
    r"C:\Python\Data Analytics\Project_3\pictorial_analysis"
)

os.makedirs(output_folder, exist_ok=True)


"""================================================================
SCENARIO 2: LINE GRAPH (HEIGHT TREND)
===================================================================

1. Select first 10 hills.
2. Select Hill Name and Height.
3. Convert Height into NumPy array.
4. Plot a line graph:
   X-axis → Hill Index
   Y-axis → Height
5. Add:
   Title: Height Variation of First 10 Hills
   Axis labels.
6. Save the graph.
================================================================"""

# Select first 10 hills
first_ten = data[['Hill Name', 'Height']].head(10)

print("\nFirst 10 Hills:")
print(first_ten)

# Convert Height into NumPy array
heights_ten = first_ten['Height'].to_numpy()

print("\nNumPy Array:")
print(heights_ten)

# Plot line graph
plt.figure(figsize=(10, 5))

plt.plot(
    np.arange(len(heights_ten)),
    heights_ten,
    marker='o',
    color='blue'
)

plt.title("Height Variation of First 10 Hills")
plt.xlabel("Hill Index")
plt.ylabel("Height (m)")

plt.grid(True)
plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "hill_heights_line.png")
)

plt.show()
plt.close()

# Find highest and lowest hills
highest_i = heights_ten.argmax()
lowest_i = heights_ten.argmin()

print(
    "\nHighest Hill:",
    first_ten['Hill Name'].iloc[highest_i],
    heights_ten[highest_i], "m"
)

print(
    "Lowest Hill:",
    first_ten['Hill Name'].iloc[lowest_i],
    heights_ten[lowest_i], "m"
)


"""================================================================
SCENARIO 3: FILTERING + BAR CHART
===================================================================

1. Filter dataset where:
   Height > 900
2. Count number of tall hills per Region.
3. Select top 4 Regions using Pandas.
4. Convert results into NumPy arrays.
5. Plot a bar chart:
   X-axis → Region
   Y-axis → Number of Hills
6. Rotate x-axis labels.
7. Save the graph.
================================================================"""

# Filter hills above 900 metres
tall_hills = data[data['Height'] > 900]

print("\nTotal Hills:", len(data))

print(
    "Hills above 900m:",
    len(tall_hills)
)

print(
    "Hills at or below 900m:",
    len(data[data['Height'] <= 900])
)

# Count tall hills per Region
region_counts = tall_hills.groupby('Region').size()

print("\nTall Hills per Region:")
print(region_counts)

# Select top 4 Regions
top_4 = region_counts.sort_values(
    ascending=False
).head(4)

print("\nTop 4 Regions:")
print(top_4)

# Convert into NumPy arrays
regions = top_4.index.to_numpy()
counts = top_4.values

# Plot bar chart
plt.figure(figsize=(10, 5))

plt.bar(
    regions,
    counts,
    color='orange'
)

plt.title("Number of Tall Hills (>900m) per Region")
plt.xlabel("Region")
plt.ylabel("Number of Hills")

plt.xticks(rotation=45)
plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "tall_hills_bar.png")
)

plt.show()
plt.close()


"""================================================================
SCENARIO 4: AGGREGATION + PIE CHART
===================================================================

1. Count number of hills per Region.
2. Select top 5 Regions using Pandas.
3. Prepare labels and values.
4. Plot a pie chart:
   Labels → Region
   Values → Number of Hills
5. Add percentage labels (autopct).
6. Save the graph.
================================================================"""

# Count hills per Region
region_counts = data['Region'].value_counts()

print("\nHills per Region:")
print(region_counts)

# Select top 5 Regions
top_5 = region_counts.head(5)

print("\nTop 5 Regions:")
print(top_5)

# Prepare labels and values
regions = top_5.index.to_numpy()
counts = top_5.values

# Plot pie chart
plt.figure(figsize=(8, 8))

plt.pie(
    counts,
    labels=regions,
    autopct='%1.1f%%',
    startangle=90
)

plt.title("Distribution of Hills by Region")

plt.tight_layout()

# Save graph
plt.savefig(
    os.path.join(output_folder, "region_distribution.png")
)

plt.show()
plt.close()

# Find region with most hills
print(
    "\nRegion with most hills:",
    regions[0]
)


"""================================================================
SCENARIO 5: ADVANCED ANALYSIS
===================================================================

1. Create a new column:
   Height_Category:
   Height >= 1000 → Very High
   800 <= Height < 1000 → High
   Height < 800 → Moderate

2. Use NumPy to:
   Calculate height differences using np.diff().

3. Plot trend of:
   Height of all hills.

4. Stacked Bar Chart:
   Show count of Height_Category per Region.

5. Histogram:
   Plot distribution of Height.
================================================================"""

# PART 1: FEATURE ENGINEERING

# Create Height_Category column
data['Height_Category'] = np.where(
    data['Height'] >= 1000,
    "Very High",
    np.where(
        data['Height'] >= 800,
        "High",
        "Moderate"
    )
)

print("\nHeight Categories:")
print(data['Height_Category'].value_counts())


# PART 2: NUMPY ANALYSIS

# Convert Height into NumPy array
heights = data['Height'].to_numpy()

# Calculate height differences using np.diff()
differences = np.diff(heights)

print("\nFirst 10 Height Differences:")
print(np.round(differences[:10], 1))

if len(differences) > 0:

    print(
        "\nBiggest Rise:",
        round(differences.max(), 1), "m"
    )

    print(
        "Biggest Fall:",
        round(differences.min(), 1), "m"
    )

    print(
        "Average Absolute Change:",
        round(np.abs(differences).mean(), 1), "m"
    )


# PART 3: VISUALIZATIONS


# 1. LINE GRAPH: HEIGHT TREND

plt.figure(figsize=(10, 5))

plt.plot(
    np.arange(len(heights)),
    heights,
    marker='o',
    color='green'
)

plt.title("Height Trend of All Hills")
plt.xlabel("Hill Index")
plt.ylabel("Height (m)")

plt.grid(True)
plt.tight_layout()

plt.savefig(
    os.path.join(output_folder, "height_trend.png")
)

plt.show()
plt.close()


# 2. STACKED BAR CHART: HEIGHT CATEGORY PER REGION

category_counts = data.pivot_table(
    index='Region',
    columns='Height_Category',
    aggfunc='size',
    fill_value=0
)

# Ensure consistent category order
category_counts = category_counts.reindex(
    columns=['Moderate', 'High', 'Very High'],
    fill_value=0
)

category_counts.plot(
    kind='bar',
    stacked=True,
    figsize=(12, 6),
    color=['skyblue', 'orange', 'green']
)

plt.title("Height Category Distribution per Region")
plt.xlabel("Region")
plt.ylabel("Number of Hills")

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    os.path.join(output_folder, "height_category_stacked.png")
)

plt.show()
plt.close()

print("\nHeight Category per Region:")
print(category_counts)


# 3. HISTOGRAM: HEIGHT DISTRIBUTION

plt.figure(figsize=(10, 5))

plt.hist(
    heights,
    bins=10,
    color='purple',
    edgecolor='black'
)

plt.title("Height Distribution")
plt.xlabel("Height (m)")
plt.ylabel("Frequency")

plt.grid(axis='y', alpha=0.3)
plt.tight_layout()

plt.savefig(
    os.path.join(output_folder, "height_histogram.png")
)

plt.show()
plt.close()


"""================================================================
PART 6: FINAL PROJECT INSIGHTS
================================================================"""

# 1. Region with highest average height

avg_by_region = data.groupby('Region')['Height'].mean()

max_by_region = data.groupby('Region')['Height'].max()

print("\n====================================")
print("          PROJECT INSIGHTS")
print("====================================")

print("\nAverage Height per Region:")
print(avg_by_region.round(1))

print("\nMaximum Height per Region:")
print(max_by_region)

print(
    "\nRegion with Highest Average Height:",
    avg_by_region.idxmax()
)

# Find tallest hill
tallest_hill = data.loc[data['Height'].idxmax()]

print(
    "\nTallest Hill:",
    tallest_hill['Hill Name']
)

print(
    "Height:",
    tallest_hill['Height'], "m"
)

print(
    "Region:",
    tallest_hill['Region']
)


# 2. Most common Height Category

common_category = data['Height_Category'].value_counts()

print("\nHeight Category Distribution:")
print(common_category)

if not common_category.empty:

    print(
        "\nMost Common Category:",
        common_category.index[0]
    )

    print(
        "Number of Hills:",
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


# 3. Height Distribution Analysis

mean_height = heights.mean()
median_height = np.median(heights)
std_height = heights.std()

skewness = data['Height'].skew()

print("\nHeight Distribution Statistics:")

print(f"Mean Height: {mean_height:.1f} m")
print(f"Median Height: {median_height:.1f} m")
print(f"Standard Deviation: {std_height:.1f} m")

print(f"Minimum Height: {heights.min()} m")
print(f"Maximum Height: {heights.max()} m")

print(f"Skewness: {skewness:.2f}")

# Calculate percentage of hills below 1100m
below_1100 = (heights < 1100).mean() * 100

print(
    f"Percentage of Hills Below 1100m: "
    f"{below_1100:.1f}%"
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
print(output_folder)

print("\nTotal graphs generated: 6")
