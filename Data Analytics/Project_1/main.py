
# =====================================================================================
# PROJECT TITLE: RAILWAY GAUGES DATA ANALYSIS
# =====================================================================================
# DATASET      : railway_gauges.csv (gauge_type, country, track_length, railway_line, ...)
# TOOLS USED   : Pandas (data analysis), NumPy (calculations), Matplotlib (graphs),
#                Seaborn (data visualization)
#
# STORY:
# Railway gauges play an important role in railway transportation across the world.
# Different countries use different track gauges depending on their railway systems,
# geographical conditions, and transportation requirements.
#
# In this project, we explore railway gauge data, clean missing values, analyze
# different gauge types, compare their usage, and visualize railway gauge patterns.
#
# Finally, we answer three important questions:
#
# "Which railway gauge type is most commonly used?
#  Which country has the highest railway track length?
#  What is the distribution pattern of different railway gauges?"
#
# HOW TO RUN : Keep this main.py file and the CSV dataset in the same folder, then
#              run: python main.py
#
# NOTE       : Graphs are saved in the current folder (and summary charts in the
#              "graphs" folder, if created below).
# =====================================================================================

# import libraries
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

"""======================================================================================
 Scenario-1--Basic Data Loading & Cleaning
=======================================================================================
1. Load the dataset into a Pandas DataFrame.
2. Display the first 5 rows and column names.
3. Check for missing values and replace them with 0.
4. Convert all gauge columns (Broad, Metre, Narrow, Total) to numeric types.
======================================================================================="""

# 1.1 Load the dataset

# FIXED: Get the folder location of main.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# FIXED: Read CSV file from the same folder as main.py
file_path = os.path.join(BASE_DIR, 'railway_gauges 1.csv')

df = pd.read_csv(file_path)

# 1.2 Display first 5 rows
print("First 5 rows of the dataset:")
#view sample data
print(df.head())

# Display column names
print("\nColumn names in the dataset:")
#checks column
print(df.columns)

# 1.3 Check for missing values
print("\nMissing values in each column:")
# missing values check
print(df.isnull().sum())

# Replace missing values with 0
df.fillna(0, inplace=True)

print("\nMissing values after replacing with 0:")
print(df.isnull().sum())

# 1.4 Convert gauge columns to numeric type
gauge_columns = ['Broad Gauge', 'Metre Gauge', 'Narrow Gauge', 'Total']

for col in gauge_columns:
    df[col] = pd.to_numeric(df[col], errors='coerce')

# Replace any NaN created during conversion(clean NaN)
df.fillna(0, inplace=True)

# FIXED: Convert Year safely into numeric format
df['Year'] = pd.to_numeric(
    df['Year'].astype(str).str[:4],
    errors='coerce'
)

# Remove invalid Year rows
df.dropna(subset=['Year'], inplace=True)

# Convert Year to integer
df['Year'] = df['Year'].astype(int)

# Sort data by Year
df = df.sort_values('Year').reset_index(drop=True)

print("\nData types after conversion:")
print(df.dtypes)


"""======================================================================================
  Scenario-2--Simple Visualization
======================================================================================

 1. Extract Year and Total columns.
 2. Plot a line graph showing Total tracks over years.
 3. Add:
  Title
  X and Y labels
 4. Identify whether the trend is increasing or decreasing
======================================================================================="""

#2.1 Extract Year and Total columns
# 2.1 Select required columns (Year and Total tracks)
data = df[['Year', 'Total']].copy()

# 2.2 Extract year part + convert to numeric (cleaning )
data['Year'] = pd.to_numeric(data['Year'], errors='coerce')

# convert Total to numeric (safe conversion)
data['Total'] = pd.to_numeric(data['Total'], errors='coerce')

# remove invalid/missing rows after conversion
data.dropna(inplace=True)

# 2.3 Plot line graph (trend visualization)
plt.figure(figsize=(10, 5))
plt.plot(data['Year'], data['Total'], marker='o')

# add chart title
plt.title('Total Railway Track Growth Over Years')

# X and Y axis labels
plt.xlabel('Year')
plt.ylabel('Total Track Length')

# 2.4 Display graph and observe trend (increase/decrease)
plt.grid(True)
#plt.savefig("simplevisualization.png")
plt.show()

# show sample data (verification)
print(data.head())

# final observation
print("\nFinal Observation:")

if len(data) >= 2:
    if data['Total'].iloc[-1] > data['Total'].iloc[0]:
        print("The trend is increasing (Railway track length is growing over the years)")
    elif data['Total'].iloc[-1] < data['Total'].iloc[0]:
        print("The trend is decreasing.")
    else:
        print("The trend is stable.")
else:
    print("Not enough data to identify the trend.")


"""======================================================================================
  Scenario-3--Filtering & Bar Chart
======================================================================================
 1. Filter the dataset for years after 2000.
 2. Select Broad Gauge, Metre Gauge, and Narrow Gauge.
 3. Plot a grouped bar chart comparing all three gauges.
 4. Add legend and proper labels.
 5. Identify which gauge dominates in recent years.
======================================================================================"""

# 3.1 Filter the dataset for years after 2000

# FIXED: Year is already converted to integer in Scenario 1
recent_df = df[df['Year'] > 2000]

# 3.2 Select Broad Gauge, Metre Gauge, and Narrow Gauge
gauge_data = recent_df[['Year', 'Broad Gauge', 'Metre Gauge', 'Narrow Gauge']].copy()

# handle missing values if any
gauge_data.fillna(0, inplace=True)

# 3.3 Plot a grouped bar chart comparing all three gauges
x = np.arange(len(gauge_data['Year']))

plt.figure(figsize=(12, 6))

plt.bar(x, gauge_data['Broad Gauge'], width=0.3, label='Broad Gauge')
plt.bar(x + 0.3, gauge_data['Metre Gauge'], width=0.3, label='Metre Gauge')
plt.bar(x + 0.6, gauge_data['Narrow Gauge'], width=0.3, label='Narrow Gauge')

# 3.4 Add legend and proper labels
plt.xticks(x + 0.3, gauge_data['Year'], rotation=45)
plt.xlabel("Year")
plt.ylabel("Number of Tracks")
plt.title("Railway Gauge Comparison After 2000")
plt.legend()

plt.tight_layout()
#plt.savefig("filter&bar.png")
plt.show()


# 3.5 Identify which gauge dominates in recent years
if not gauge_data.empty:
    recent_totals = gauge_data[
        ['Broad Gauge', 'Metre Gauge', 'Narrow Gauge']
    ].sum()

    print("Gauge dominating in recent years:", recent_totals.idxmax())
else:
    print("No railway records available after 2000.")


"""======================================================================================
Scenario 4: Feature Engineering + Pie Chart
======================================================================================
 1. Calculate total sum of each gauge across all years.
 2. Create a new structure (Series/DataFrame) for totals.
 3. Plot a pie chart showing percentage contribution.
 4. Add percentage labels (autopct).
 5. Interpret which gauge contributes the most.
======================================================================================"""

# 4.1 Calculate total sum of each gauge across all years
totals = df[['Broad Gauge','Metre Gauge','Narrow Gauge']].sum()

# 4.2 Create a new structure (Series/DataFrame) for totals
print("Gauge Totals:\n", totals)

# 4.3 Plot a pie chart showing percentage contribution
plt.figure(figsize=(7,7))

plt.pie(
    totals,
    labels=totals.index,
# 4.4 Add percentage labels (autopct)
    autopct='%1.1f%%',

    startangle=140
)

plt.title("Gauge Contribution (%)")
#plt.savefig("piechart.png")
plt.show()

# 4.5 Interpret which gauge contributes the most
print("Highest contributing gauge:", totals.idxmax())


"""======================================================================================
Scenario 5: Advanced Analysis + Multiple Graphs
======================================================================================
 1. Create new columns:
  % Broad Gauge
  % Metre Gauge
  % Narrow Gauge
 2. Use NumPy (np.diff) to calculate yearly growth of Total tracks.
 3. Plot:
  Line graph for all gauges
  Stacked bar chart showing composition
 4. Highlight:
  Years with highest growth
  Decline in any gauge
 5. Provide a final conclusion:
 Is the railway system shifting towards a single dominant gauge?
======================================================================================"""

# 5.1 Create new columns:
# % Broad Gauge, % Metre Gauge, % Narrow Gauge

# FIXED: Avoid division by zero
df['% Broad Gauge'] = np.where(
    df['Total'] != 0,
    (df['Broad Gauge'] / df['Total']) * 100,
    0
)

df['% Metre Gauge'] = np.where(
    df['Total'] != 0,
    (df['Metre Gauge'] / df['Total']) * 100,
    0
)

df['% Narrow Gauge'] = np.where(
    df['Total'] != 0,
    (df['Narrow Gauge'] / df['Total']) * 100,
    0
)


# 5.2 Use NumPy (np.diff) to calculate yearly growth of Total tracks
growth = np.diff(df['Total'])
df['Growth'] = [None] + list(growth)

# 5.3.1 Plot Line Graph for all gauges
plt.figure(figsize=(10,5))

plt.plot(df['Year'], df['Broad Gauge'], label='Broad Gauge')
plt.plot(df['Year'], df['Metre Gauge'], label='Metre Gauge')
plt.plot(df['Year'], df['Narrow Gauge'], label='Narrow Gauge')

plt.xticks(rotation=90)
plt.title("Gauge Trends Over Time")
plt.xlabel("Year")
plt.ylabel("Track Length")
plt.legend()
plt.grid()

#plt.savefig("linegr.png")

plt.tight_layout()
plt.show()


# 5.3.2 Plot Stacked Bar Chart showing composition
plt.figure(figsize=(12,6))

plt.bar(df['Year'], df['Broad Gauge'], label='Broad Gauge')
plt.bar(df['Year'], df['Metre Gauge'],
        bottom=df['Broad Gauge'], label='Metre Gauge')
plt.bar(df['Year'], df['Narrow Gauge'],
        bottom=df['Broad Gauge'] + df['Metre Gauge'],
        label='Narrow Gauge')

plt.xticks(rotation=90)
plt.title("Gauge Composition Over Time")
plt.xlabel("Year")
plt.ylabel("Track Length")
plt.legend()

#plt.savefig("5barchart.png")
plt.tight_layout()
plt.show()


# 5.4.1 Highlight Years with highest growth
valid_growth = df.dropna(subset=['Growth'])

if not valid_growth.empty:
    max_growth_year = valid_growth.loc[
        valid_growth['Growth'].idxmax(), 'Year'
    ]
    print("Year with highest growth:", max_growth_year)
else:
    print("Not enough data to calculate highest growth.")


# 5.4.2 Highlight decline in any gauge
print("Broad Gauge declining years:",
      df['Year'][df['Broad Gauge'].diff() < 0].tolist())

print("Metre Gauge declining years:",
      df['Year'][df['Metre Gauge'].diff() < 0].tolist())

print("Narrow Gauge declining years:",
      df['Year'][df['Narrow Gauge'].diff() < 0].tolist())


# 5.5 Provide final conclusion:
print("\nConclusion:")

if len(df) >= 2:
    if df['% Broad Gauge'].iloc[-1] > df['% Broad Gauge'].iloc[0]:
        print("The railway system is shifting towards Broad Gauge.")
    elif df['% Broad Gauge'].iloc[-1] < df['% Broad Gauge'].iloc[0]:
        print("The percentage share of Broad Gauge is decreasing.")
    else:
        print("The Broad Gauge percentage share is unchanged.")

print("\nRailway Gauges Project Completed Successfully!")
