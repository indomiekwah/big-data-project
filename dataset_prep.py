import pandas as pd

# Read without header
df = pd.read_csv('tweets_raw.csv', 
                   header=None, 
                   names=['sentiment', 'id', 'date', 'flag', 'user', 'text'],
                   encoding='latin-1')

# Sampling untuk testing (1600000 rows = 14GB, slow untuk docker!)
# Ambil sample untuk testing dulu
sample_df = df.sample(n=10000, random_state=42)

# Save dengan header
sample_df.to_csv('tweets_sample_10k.csv', index=False)

print(f"Original rows: {len(df)}")
print(f"Sample rows: {len(sample_df)}")
print(sample_df.head())