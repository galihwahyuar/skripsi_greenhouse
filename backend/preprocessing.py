import warnings
from sklearn.impute import SimpleImputer

warnings.filterwarnings('ignore')

def handle_missing_values(df):
    imputer = SimpleImputer(strategy='median')
    df[['temperature', 'humidity', 'conductivity']] = imputer.fit_transform(
        df[['temperature', 'humidity', 'conductivity']]
    )
    return df

def remove_outliers(df, columns):
    for col in columns:
        if col in df.columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR
            df = df[(df[col] >= lower) & (df[col] <= upper)]
    return df
