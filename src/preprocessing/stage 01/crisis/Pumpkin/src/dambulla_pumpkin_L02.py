
# ============================================================
# DAMBULLA PUMPKIN PRICE PREPROCESSING
# Steps 1-4: Inspect, identify gaps, test interpolation,
# and prepare short-gap imputation.
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

# Excel file must be in the same folder as this Python script
BASE_FOLDER = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_FOLDER / "data" / "input" / "Pumpkin_Dambulla_L02.csv"
OUTPUT_FILE = BASE_FOLDER / "data" / "output" / "Pumpkin_Dambulla_L02_Results.csv"

DATE_COLUMN = "Date"
PRICE_COLUMN = "Dambulla Price(Rs.)"

# Maximum number of consecutive missing weekdays to fill
MAX_GAP_TO_FILL = 3

# Number of artificial test blocks per gap size
VALIDATION_REPETITIONS = 100

# Reproducible random selection for validation
RANDOM_SEED = 42


# ------------------------------------------------------------
# STEP 1: LOAD AND INSPECT THE ORIGINAL DATA
# ------------------------------------------------------------

print("\n========== STEP 1: LOAD DATA ==========")

df = pd.read_csv(INPUT_FILE)
# Check that the required columns exist
required_columns = [DATE_COLUMN, PRICE_COLUMN]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Required column not found: {col}")

# Convert Date into datetime format
df[DATE_COLUMN] = pd.to_datetime(
    df[DATE_COLUMN],
    errors="coerce"
)

# Check invalid dates
invalid_dates = df[DATE_COLUMN].isna().sum()

if invalid_dates > 0:
    raise ValueError(
        f"There are {invalid_dates} invalid dates. "
        "Please correct them before continuing."
    )

# Sort the dataset chronologically
df = df.sort_values(DATE_COLUMN).reset_index(drop=True)

# Check duplicate dates
duplicate_dates = df[df[DATE_COLUMN].duplicated(keep=False)]

print("Original dataset shape:", df.shape)
print("Date range:",
      df[DATE_COLUMN].min(),
      "to",
      df[DATE_COLUMN].max())

print("Duplicate date rows:", len(duplicate_dates))

# Stop if dates are duplicated.
# We should investigate these rather than delete them automatically.
if not duplicate_dates.empty:
    print("\nDuplicate date records:")
    print(duplicate_dates.to_string(index=False))

    raise ValueError(
        "Duplicate dates found. Investigate them before proceeding."
    )

# Check original Dambulla missing values
print("\nOriginal Dambulla missing values:",
      df[PRICE_COLUMN].isna().sum())

print("Original Dambulla available values:",
      df[PRICE_COLUMN].notna().sum())


# ------------------------------------------------------------
# STEP 2: SEPARATE WEEKENDS FROM MISSING WEEKDAY PRICES
# ------------------------------------------------------------

print("\n========== STEP 2: WEEKDAY DATA ==========")

# Keep a separate copy of the original dataset
df_original = df.copy()

# Monday = 0, Tuesday = 1, ..., Saturday = 5, Sunday = 6
df["Day_of_Week"] = df[DATE_COLUMN].dt.day_name()

# Identify weekends
weekend_mask = df[DATE_COLUMN].dt.dayofweek >= 5

weekend_df = df.loc[weekend_mask].copy()

# Keep weekdays only for price-gap analysis
weekday_df = df.loc[~weekend_mask].copy()

print("Total original records:", len(df))
print("Weekend records:", len(weekend_df))
print("Weekday records:", len(weekday_df))

print("\nDambulla prices on weekends:")
print(weekend_df[PRICE_COLUMN].notna().value_counts())

print("\nDambulla missing weekday prices:",
      weekday_df[PRICE_COLUMN].isna().sum())

print("Dambulla available weekday prices:",
      weekday_df[PRICE_COLUMN].notna().sum())

# We retain weekend records separately.
# We do not create artificial weekend prices.


# ------------------------------------------------------------
# STEP 3: IDENTIFY ALL CONSECUTIVE MISSING WEEKDAY GAPS
# ------------------------------------------------------------

print("\n========== STEP 3: MISSING GAP REPORT ==========")

def find_missing_gaps(data, column):

    temp = data[[DATE_COLUMN, column]].copy()

    temp = temp.sort_values(DATE_COLUMN).reset_index(drop=True)

    # True means the price is missing
    missing = temp[column].isna()

    # Assign a group number whenever missing/non-missing status changes
    group_number = missing.ne(missing.shift()).cumsum()

    # Keep only missing rows and group consecutive missing records
    gaps = (
        temp.loc[missing]
        .groupby(group_number[missing])
        .agg(
            Start_Date=(DATE_COLUMN, "min"),
            End_Date=(DATE_COLUMN, "max"),
            Missing_Weekdays=(DATE_COLUMN, "size")
        )
        .reset_index(drop=True)
    )

    return gaps.sort_values(
        "Missing_Weekdays",
        ascending=False
    ).reset_index(drop=True)


# Generate Dambulla gap report
dambulla_gaps = find_missing_gaps(
    weekday_df,
    PRICE_COLUMN
)

print("\nAll Dambulla missing weekday gaps:")
print(dambulla_gaps.to_string(index=False))

# Classify the gaps
def classify_gap(number_of_days):

    if number_of_days <= 3:
        return "1-3 weekdays"

    elif number_of_days <= 5:
        return "4-5 weekdays"

    elif number_of_days <= 7:
        return "6-7 weekdays"

    else:
        return "More than 7 weekdays"


dambulla_gaps["Gap_Category"] = (
    dambulla_gaps["Missing_Weekdays"].apply(classify_gap)
)

print("\nNumber of gaps in each category:")
print(
    dambulla_gaps["Gap_Category"]
    .value_counts()
    .to_string()
)

print("\nTotal missing weekday observations:",
      dambulla_gaps["Missing_Weekdays"].sum())


# ------------------------------------------------------------
# STEP 4: VALIDATE LINEAR INTERPOLATION
# ------------------------------------------------------------

print("\n========== STEP 4: INTERPOLATION VALIDATION ==========")

def validate_interpolation(
    data,
    column,
    gap_size,
    repetitions=100,
    seed=42
):

    # Use original weekday prices, before imputation
    series = (
        data.set_index(DATE_COLUMN)[column]
        .sort_index()
        .copy()
    )

    rng = np.random.default_rng(seed)

    # Find possible blocks where:
    # left endpoint, hidden values and right endpoint
    # are all originally observed.
    possible_starts = []

    for start in range(len(series) - gap_size - 1):

        window = series.iloc[
            start : start + gap_size + 2
        ]

        if window.notna().all():
            possible_starts.append(start)

    if len(possible_starts) == 0:

        return {
            "Gap_Size": gap_size,
            "Tested_Blocks": 0,
            "Tested_Values": 0,
            "MAE": np.nan,
            "RMSE": np.nan
        }

    # Select random test blocks without replacement
    number_to_test = min(
        repetitions,
        len(possible_starts)
    )

    selected_starts = rng.choice(
        possible_starts,
        size=number_to_test,
        replace=False
    )

    actual_values = []
    predicted_values = []

    for start in selected_starts:

        # Make a temporary copy
        test_series = series.copy()

        # Positions to hide
        hidden_positions = range(
            start + 1,
            start + gap_size + 1
        )

        # Store actual values
        actual = test_series.iloc[
            start + 1 : start + gap_size + 1
        ].copy()

        # Temporarily hide those prices
        test_series.iloc[
            start + 1 : start + gap_size + 1
        ] = np.nan

        # Estimate the hidden prices
        estimated_series = test_series.interpolate(
            method="time",
            limit_area="inside"
        )

        predicted = estimated_series.iloc[
            start + 1 : start + gap_size + 1
        ]

        # Keep only successful estimates
        if predicted.notna().all():

            actual_values.extend(actual.tolist())
            predicted_values.extend(predicted.tolist())

    if len(actual_values) == 0:

        return {
            "Gap_Size": gap_size,
            "Tested_Blocks": 0,
            "Tested_Values": 0,
            "MAE": np.nan,
            "RMSE": np.nan
        }

    actual_values = np.array(actual_values)
    predicted_values = np.array(predicted_values)

    # Calculate Mean Absolute Error
    mae = np.mean(
        np.abs(actual_values - predicted_values)
    )

    # Calculate Root Mean Squared Error
    rmse = np.sqrt(
        np.mean(
            (actual_values - predicted_values) ** 2
        )
    )

    return {
        "Gap_Size": gap_size,
        "Tested_Blocks": number_to_test,
        "Tested_Values": len(actual_values),
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2)
    }


# Test interpolation for 1, 2 and 3 missing weekdays
validation_results = []

for gap_size in [1, 2, 3]:

    result = validate_interpolation(
        weekday_df,
        PRICE_COLUMN,
        gap_size=gap_size,
        repetitions=VALIDATION_REPETITIONS,
        seed=RANDOM_SEED + gap_size
    )

    validation_results.append(result)


validation_df = pd.DataFrame(validation_results)

print("\nInterpolation validation results:")
print(validation_df.to_string(index=False))


# ------------------------------------------------------------
# STEP 4B: APPLY SHORT-GAP INTERPOLATION TO DAMBULLA
# ------------------------------------------------------------

print("\n========== SHORT-GAP IMPUTATION ==========")

def fill_short_gaps(data, column, max_gap=3):

    # Keep original values
    result = data[column].copy()

    # Generate candidate interpolated values
    candidate = result.interpolate(
        method="time",
        limit_area="inside"
    )

    # Identify missing values
    missing = result.isna()

    # Group consecutive missing values
    group_number = missing.ne(missing.shift()).cumsum()

    # Examine each complete missing group
    for group_id in group_number[missing].unique():

        gap_positions = result.index[
            (group_number == group_id) & missing
        ]

        # Fill only if the complete gap is within the limit
        if len(gap_positions) <= max_gap:

            result.loc[gap_positions] = (
                candidate.loc[gap_positions]
            )

    return result


# Set Date as index for time-based interpolation
processed_df = weekday_df.set_index(
    DATE_COLUMN
).copy()

# Preserve original Dambulla prices
processed_df["Dambulla_Original"] = (
    processed_df[PRICE_COLUMN]
)

# Apply interpolation to gaps of 3 weekdays or fewer
processed_df[PRICE_COLUMN] = fill_short_gaps(
    processed_df,
    PRICE_COLUMN,
    max_gap=MAX_GAP_TO_FILL
)

# Create an indicator for estimated values
processed_df["Dambulla_Imputed"] = (
    processed_df["Dambulla_Original"].isna()
    & processed_df[PRICE_COLUMN].notna()
)

# Create an indicator for values that remain missing
processed_df["Dambulla_Remains_Missing"] = (
    processed_df[PRICE_COLUMN].isna()
)

processed_df = processed_df.reset_index()

print("\nOriginal missing weekday prices:",
      processed_df["Dambulla_Original"].isna().sum())

print("Estimated Dambulla prices:",
      processed_df["Dambulla_Imputed"].sum())

print("Remaining missing Dambulla prices:",
      processed_df[PRICE_COLUMN].isna().sum())


# ------------------------------------------------------------
# EXPORT RESULTS TO A NEW EXCEL WORKBOOK
# ------------------------------------------------------------

print("\n========== EXPORT RESULTS ==========")

missing_summary = pd.DataFrame({
    "Measure": [
        "Original total records",
        "Weekend records",
        "Weekday records",
        "Original missing weekday Dambulla prices",
        "Estimated Dambulla prices",
        "Remaining missing weekday Dambulla prices"
    ],

    "Value": [
        len(df_original),
        len(weekend_df),
        len(weekday_df),
        processed_df["Dambulla_Original"].isna().sum(),
        processed_df["Dambulla_Imputed"].sum(),
        processed_df[PRICE_COLUMN].isna().sum()
    ]
})


with pd.ExcelWriter(
    OUTPUT_FILE,
    engine="openpyxl"
) as writer:

    # Original weekday records and processed Dambulla prices
    processed_df.to_excel(
        writer,
        sheet_name="Dambulla_Processed",
        index=False
    )

    # All identified missing gaps
    dambulla_gaps.to_excel(
        writer,
        sheet_name="Dambulla_Gap_Report",
        index=False
    )

    # Validation results
    validation_df.to_excel(
        writer,
        sheet_name="Interpolation_Validation",
        index=False
    )

    # Summary
    missing_summary.to_excel(
        writer,
        sheet_name="Summary",
        index=False
    )

    # Original weekend records, retained separately
    weekend_df.to_excel(
        writer,
        sheet_name="Weekend_Records",
        index=False
    )


print("\nProcessing completed successfully!")
print("Output file:", OUTPUT_FILE)
