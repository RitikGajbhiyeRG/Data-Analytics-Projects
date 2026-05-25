import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import os
import itertools

print(os.getenv("GOOGLE_API_KEY"))







Tk().withdraw()

graph_folder = os.path.join(os.path.dirname(__file__), "Graphs")
os.makedirs(graph_folder, exist_ok=True)

# Control flag for showing plot popups. Defaults to False so script runs seamlessly in background.
SHOW_PLOTS = False
def save_fig(fig, name):
    path = os.path.join(graph_folder, f"{name}.png")
    fig.savefig(path, dpi=200, bbox_inches='tight')
    print(f"Saved figure: {path}")

def show_or_close_plot(fig=None):
    if SHOW_PLOTS:
        plt.show()
    else:
        if fig:
            plt.close(fig)
        else:
            plt.close('all')












#section 1: dataset selection
print('''======== Now we have to select a dataset file ========
======== select a file from your pc ===========''')

print("Press Enter to proceed...")
input()


file_path = askopenfilename(
    title="Select Dataset File",
    filetypes=[
        ("Dataset Files", "*.csv *.xlsx *.xls"),
        ("CSV Files", "*.csv"),
        ("Excel Files", "*.xlsx *.xls")
    ]
)

extension = os.path.splitext(file_path)[1]

if extension == ".csv":
    df = pd.read_csv(file_path)
elif extension in [".xlsx", ".xls"]:
    df = pd.read_excel(file_path)
else:
    print("Unsupported file format!")
    exit()

# Apply cleaning upfront so all subsequent column profiling and processing maps perfectly
df = df.clean_names()
df = df.remove_empty()
df = df.drop_duplicates()

print("\nDataset Loaded and Pre-cleaned Successfully!\n")

print("Section 1 Completed")













# Section 2 : Dataset Inspection
column_names = df.columns
print("\n===== COLUMN NAMES =====")
print(column_names)
print("\n===== DATASET INFO =====")
df.info()
print("\n===== DATA TYPES =====")
print(df.dtypes)

if df.isnull().sum().sum() > 0:
    print('\nThe Dataset Has Null Values !!!')
else:
    print('\nThe Dataset Has No Null Values !!!')
print("\n===== DATASET HEAD =====")
print(df.head())

print("Section 2 Completed")
















#section 3 : column profiling and classification
column_profiles=[]

numerical_columns=[]
categorical_columns=[]
datetime_columns=[]
text_columns=[]
identifier_columns=[]

for column in df.columns:

    profile={}

    profile["name"]=column
    profile["datatype"]=str(df[column].dtype)
    profile["unique_values"]=df[column].nunique()
    profile["null_values"]=df[column].isnull().sum()
    profile["sample_values"]=df[column].head(3).tolist()

    role="unknown"

    col_name=column.lower()

    if any(word in col_name for word in [
        "id",
        "customer_id",
        "product_id"
    ]):
        role="identifier"

        identifier_columns.append(column)
    elif any(word in col_name for word in [
        "date",
        "time",
        "year",
        "month"
    ]):
        role="datetime"
        datetime_columns.append(column)
    elif df[column].dtype in ["int64","float64"]:
        numerical_columns.append(column)
        if df[column].max()<100:
            role="quantity"
        else:
            role="monetary"
    elif pd.api.types.is_string_dtype(df[column]):
        avg_length=df[column].astype(str).str.len().mean()
        unique_ratio=df[column].nunique()/len(df)

        if unique_ratio<0.5 and avg_length<30:
            role="categorical"
            categorical_columns.append(column)
        else:
            role="text"
            text_columns.append(column)
    profile["role"]=role
    column_profiles.append(profile)

print("\n===== COLUMN CLASSIFICATION =====")
for profile in column_profiles:
    print("\n----------------------")
    print("Column Name :",profile["name"])
    print("Datatype :",profile["datatype"])
    print("Unique Values :",profile["unique_values"])
    print("Null Values :",profile["null_values"])
    print("Role :",profile["role"])
    print("Sample Values :")
    for value in profile["sample_values"]:
        print(" -",value)


print("\n===== GROUPED COLUMNS =====")
print("\nNumerical Columns :")
print(numerical_columns)

print("\nCategorical Columns :")
print(categorical_columns)

print("\nDatetime Columns :")
print(datetime_columns)

print("\nText Columns :")
print(text_columns)

print("\nIdentifier Columns :")
print(identifier_columns)


print("Section 3 Completed")












#section 4 : data quality assessment
for profile in column_profiles:

    column=profile["name"]
    role=profile["role"]

    if role=="monetary":
        df[column]=df[column].fillna(
            df[column].median()
        )

    elif role=="quantity":
        df[column]=df[column].fillna(0)
    elif role=="categorical":
        df[column]=df[column].fillna(
            "Unknown"
        )
    elif role=="text":
        df[column]=df[column].fillna(
            "Unknown"
        )
    elif role=="datetime":
        df[column]=pd.to_datetime(
            df[column],
            errors="coerce"
        )
    if pd.api.types.is_string_dtype(df[column]):

        df[column]=df[column].str.strip()

print("\n===== CLEANED DATASET =====")
print(df.head())

print("\n===== NULL VALUES AFTER CLEANING =====")
print(df.isnull().sum())


print("Section 4 Completed")
















#section 5 : Univariate Analysis
# print("\n===== UNIVARIATE ANALYSIS FOR NUMERICAL COLUMNS =====")
if numerical_columns:
    num_cols = len(numerical_columns)
    fig, axes = plt.subplots(2, num_cols, figsize=(6 * num_cols, 10))
    if num_cols == 1:
        axes = axes.reshape(2, 1)

    for idx, column in enumerate(numerical_columns):
        hist_ax = axes[0, idx]
        box_ax = axes[1, idx]

        sns.histplot(
            data=df,
            x=column,
            bins=20,
            kde=True,
            color='skyblue',
            label='Histogram',
            ax=hist_ax
        )
        hist_ax.set_title(f'Univariate Comparison: {column}')
        hist_ax.set_xlabel('Values')
        hist_ax.set_ylabel('Count')
        hist_ax.legend()

        sns.boxplot(
            data=df,
            y=column,
            color='lightgreen',
            ax=box_ax
        )
        box_ax.set_title(f'Boxplot: {column}')
        box_ax.set_xlabel('')
        box_ax.set_ylabel(column)

    fig.suptitle('Univariate Analysis of Numerical Columns', fontsize=16, y=1.02)
    plt.tight_layout()
    save_fig(fig, 'univariate_numeric')
    show_or_close_plot(fig)
else:
    print("No numerical columns available for univariate analysis.")

print("\n===== UNIVARIATE ANALYSIS FOR CATEGORICAL COLUMNS =====")

if categorical_columns:
    cat_cols = len(categorical_columns)
    fig, axes = plt.subplots(2, cat_cols, figsize=(6 * cat_cols, 10))
    if cat_cols == 1:
        axes = axes.reshape(2, 1)

    for idx, column in enumerate(categorical_columns):
        count_ax = axes[0, idx]
        bar_ax = axes[1, idx]

        order = df[column].value_counts().index
        sns.countplot(
            data=df,
            x=column,
            order=order,
            palette='pastel',
            ax=count_ax
        )
        count_ax.set_title(f'Countplot: {column}')
        count_ax.set_xlabel(column)
        count_ax.set_ylabel('Count')
        count_ax.tick_params(axis='x', rotation=45)

        counts = df[column].value_counts().reset_index()
        counts.columns = [column, 'count']
        sns.barplot(
            data=counts,
            x=column,
            y='count',
            palette='Blues_d',
            ax=bar_ax
        )
        bar_ax.set_title(f'Barplot: {column}')
        bar_ax.set_xlabel(column)
        bar_ax.set_ylabel('Count')
        bar_ax.tick_params(axis='x', rotation=45)

    fig.suptitle('Univariate Analysis of Categorical Columns', fontsize=16, y=1.02)
    plt.tight_layout()
    save_fig(fig, 'univariate_categorical')
    show_or_close_plot(fig)
else:
    print("No categorical columns available for univariate analysis.")

print("Section 5 Completed")













#section 6 : bivariate analysis
print("\n===== BIVARIATE ANALYSIS: Numerical vs Numerical =====")
if len(numerical_columns) >= 2:
    numeric_df = df[numerical_columns].dropna()
    corr = numeric_df.corr()
    print("\nCorrelation matrix for numerical columns:")
    print(corr)

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f', square=True, ax=ax)
    ax.set_title('Numerical Column Correlation Matrix')
    plt.tight_layout()
    save_fig(fig, 'bivariate_numeric_correlation')
    show_or_close_plot(fig)

    pairs = list(itertools.combinations(numerical_columns, 2))
    max_pairs = min(len(pairs), 4)

    for x_col, y_col in pairs[:max_pairs]:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.scatterplot(data=df, x=x_col, y=y_col, ax=ax, color='teal')
        ax.set_title(f'Scatter Plot: {x_col} vs {y_col}')
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        plt.tight_layout()
        save_fig(fig, f'bivariate_numeric_scatter_{x_col}_vs_{y_col}')
        show_or_close_plot(fig)
else:
    print("Not enough numerical columns for numerical vs numerical analysis.")

print("\n===== BIVARIATE ANALYSIS: Numerical vs Categorical =====")
if numerical_columns and categorical_columns:
    for num_col in numerical_columns[:2]:
        for cat_col in categorical_columns[:2]:
            fig, ax = plt.subplots(figsize=(10, 5))
            sns.boxplot(data=df, x=cat_col, y=num_col, palette='pastel', ax=ax)
            ax.set_title(f'Numerical vs Categorical: {num_col} by {cat_col}')
            ax.set_xlabel(cat_col)
            ax.set_ylabel(num_col)
            ax.tick_params(axis='x', rotation=45)
            plt.tight_layout()
            save_fig(fig, f'bivariate_numeric_vs_categorical_{num_col}_by_{cat_col}')
            show_or_close_plot(fig)
else:
    print("Not enough numerical and categorical columns for numerical vs categorical analysis.")

print("\n===== BIVARIATE ANALYSIS: Categorical vs Categorical =====")
if len(categorical_columns) >= 2:
    pairs = list(itertools.combinations(categorical_columns, 2))
    for cat_x, cat_y in pairs[:3]:
        ct = pd.crosstab(df[cat_x], df[cat_y])
        print(f"\nCrosstab counts for {cat_x} vs {cat_y}:")
        print(ct)

        fig, ax = plt.subplots(figsize=(10, 6))
        sns.heatmap(ct, annot=True, fmt='d', cmap='Blues', ax=ax)
        ax.set_title(f'Categorical Crosstab: {cat_x} vs {cat_y}')
        ax.set_xlabel(cat_y)
        ax.set_ylabel(cat_x)
        plt.tight_layout()
        save_fig(fig, f'bivariate_categorical_crosstab_{cat_x}_vs_{cat_y}')
        show_or_close_plot(fig)
else:
    print("Not enough categorical columns for categorical vs categorical analysis.")
print("Section 6 Completed")












#section 7 : story generation
