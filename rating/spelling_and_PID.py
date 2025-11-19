import pandas as pd
"""
This script cleans the video coding data

1. Corrects Participants column by extracting PID from filename
2. Corrects misspelling of sucess -> success

IMPORTANT: 
Run this script before attempting to run the scripts to convert to JASP format (to_long_JASP.py)

"""
# --- To run this script yourself ---
# 1. Place your raw CSV ("rating_252.csv") in the same directory.
# 2. Change the 'input_path' and 'output_path' variables below.
# 3. Run the script from your terminal: python spelling_and_PID.py

input_path = 'rating_252.csv'
output_path = 'rating_252_updated.csv'

df = pd.read_csv(input_path)

# 1. Update 'participant' column based on the first 2 digits of 'filename'
df['participant'] = df['filename'].astype(str).str[:2].astype(int)

# 2. Correct spelling of "Success" in the 'videoLabels' column
df['videoLabels'] = df['videoLabels'].str.replace('Sucess', 'Success')

# Save the final processed file

df.to_csv(output_path, index=False)

print(f"Processing complete. File saved to {output_path}")