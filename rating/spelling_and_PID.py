import pandas as pd

# Load the original dataset
file_path = 'rating_252.csv'
df = pd.read_csv(file_path)

# 1. Update 'participant' column based on the first 2 digits of 'filename'
df['participant'] = df['filename'].astype(str).str[:2].astype(int)

# 2. Correct spelling of "Success" in the 'videoLabels' column
df['videoLabels'] = df['videoLabels'].str.replace('Sucess', 'Success')

# Save the final processed file
output_path = 'rating_252_updated.csv'
df.to_csv(output_path, index=False)

print(f"Processing complete. File saved to {output_path}")