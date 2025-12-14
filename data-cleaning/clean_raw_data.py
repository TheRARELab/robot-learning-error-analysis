import pandas as pd
"""
Cleans raw video coding CSV

1. Sort by participant/condition/run from filename (format: PPCR, example 0111)
2. Corrects misspelling of sucess -> success

IMPORTANT: 
Run this script before attempting to run the scripts to convert to JASP format (to_long_JASP.py)

"""
# --- To run this script yourself ---
# 1. Place your raw CSV ("rating_raw.csv") in the same directory.
# 2. Change the 'input_path' and 'output_path' variables below.
# 3. Run the script from your terminal: python spelling_and_PID.py

def main():
    input_path = 'rating_raw.csv'
    output_path = 'rating_raw.csv'

    df = pd.read_csv(input_path)

    # Ensure filename is a clean string and remove any trailing .mp4 (do NOT add a new column)
    df['filename'] = df['filename'].astype(str).str.strip()
    filename_noext = df['filename'].str.replace(r'\.mp4$', '', regex=True)

    # Parse filename_noext into participant (2 digits), condition (1 digit), run (1 digit)
    pattern = r'^(\d{2})(\d)(\d)$'
    parsed = filename_noext.str.extract(pattern)
    parsed.columns = ['participant_str', 'condition_str', 'run_str']
    
    # Replace participant, condition, run
    df['participant'] = pd.to_numeric(parsed['participant_str'], errors='coerce').astype('Int64')
    df['condition']   = pd.to_numeric(parsed['condition_str'], errors='coerce').astype('Int64')
    df['run']         = pd.to_numeric(parsed['run_str'], errors='coerce').astype('Int64')

    # Correct spelling of "Success" in the 'videoLabels' column
    df['videoLabels'] = df['videoLabels'].fillna('').astype(str).str.replace('Sucess', 'Success', regex=False)

    # Order rows by participant → condition → run
    df.sort_values(by=['participant', 'condition', 'run'], inplace=True, ignore_index=True)

    # Write cleaned output CSV
    df.to_csv(output_path, index=False)
    print(f"Processing complete. File saved to {output_path}")

if __name__ == '__main__':
    main()
