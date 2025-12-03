import pandas as pd
import numpy as np

def generate_mock_users(input_csv='data/user_data.csv', output_csv='data/processed_users.csv', n_users=1000, seed=42):
    """
    Loads survey data, applies One-Hot Encoding to 'ilgi_alanlari', 
    and samples with replacement to create a larger dataset.
    """
    np.random.seed(seed)
    
    print(f"Loading data from {input_csv}...")
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: {input_csv} not found.")
        return None

    df['ilgi_alanlari'] = df['ilgi_alanlari'].fillna('').astype(str)
    df['ilgi_alanlari'] = df['ilgi_alanlari'].str.split(';')

    df_exploded = df.explode('ilgi_alanlari')

    df_exploded['ilgi_alanlari'] = df_exploded['ilgi_alanlari'].str.strip()
    
    one_hot = pd.get_dummies(df_exploded['ilgi_alanlari'])
    one_hot_grouped = one_hot.groupby(df_exploded.index).sum()
    
    df_final = df.join(one_hot_grouped)
    
    print(f"Original data shape: {df_final.shape}")
    print("Interest columns found:", one_hot_grouped.columns.tolist())

    df_expanded = df_final.sample(n=n_users, replace=True, random_state=seed).reset_index(drop=True)
    
    df_expanded['user_id'] = range(n_users)
    
    print(f"Expanded data shape: {df_expanded.shape}")
    
    df_expanded.to_csv(output_csv, index=False)
    print(f"Processed data saved to {output_csv}")
    
    return df_expanded

if __name__ == "__main__":
    generate_mock_users()

