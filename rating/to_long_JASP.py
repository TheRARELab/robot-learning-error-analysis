import pandas as pd
import json
import sys
import io

def clean_video_data(input_file, output_file):
    """
    Cleans the video coding CSV file and transforms it into the format
    specified for JASP analysis.
    
    Args:
        input_file (str): The file path for the input CSV.
        output_file (str): The file path to save the cleaned CSV.
    """
    try:
        # Load the raw CSV data
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return
    except Exception as e:
        print(f"Error reading CSV '{input_file}': {e}")
        return

    processed_data = []
    # Mapping for the 'Condition' column as requested
    condition_map = {1: 'human-human', 2: 'ACT', 3: 'Diffusion'}

    # Iterate over each row in the original DataFrame
    for index, row in df.iterrows():
        new_row = {}

        # 1. Basic column mapping
        try:
            # PID (from participant)
            new_row['PID'] = int(row['participant'])
            # Condition (map 1, 2, 3 to categorical strings)
            new_row['Condition'] = condition_map.get(row['condition'], 'Unknown')
            # trial (from run)
            new_row['trial'] = int(row['run'])
        except Exception as e:
            print(f"Warning: Skipping row {index} due to basic mapping error: {e} (PID: {row.get('participant')}, Cond: {row.get('condition')}, Run: {row.get('run')})", file=sys.stderr)
            continue  # Skip this row if basic info is unparseable

        # 2. Initialize all video-label-derived columns
        # These will be populated by parsing the 'videoLabels' column
        new_row['Completion_Time_sec'] = 0.0
        new_row['Task_Success'] = 0  # Default to 0 (failure)
        new_row['Safety_Conflict_count'] = 0
        new_row['Safety_Avoidance_count'] = 0
        new_row['Passive_Wait_sec'] = 0.0
        new_row['Redundant_Retrieval_count'] = 0
        new_row['Task_Model_Uncertainty_count'] = 0
        new_row['Capability_Miscalibration_count'] = 0
        new_row['Missed_Grab_count'] = 0
        new_row['Slippage_count'] = 0
        new_row['Binary_Passive_wait'] = 0

        # 3. Process the 'videoLabels' JSON string
        video_labels_str = row.get('videoLabels', '[]')  # Get string, default to '[]'
        
        # Handle cases where the label data is missing (NaN)
        if pd.isna(video_labels_str):
            video_labels_str = '[]'

        try:
            # Clean the double-escaped quotes (e.g., \"\" -> \")
            cleaned_str = video_labels_str.replace('\"\"', '\"')
            
            # Load the JSON string into a Python list
            labels_list = json.loads(cleaned_str)

            if not isinstance(labels_list, list):
                print(f"Warning: Row {index} videoLabels (ID: {row.get('id')}) is not a list. Skipping labels.", file=sys.stderr)
                labels_list = []

            # Iterate through each label object (e.g., {'ranges': ..., 'timelinelabels': ...})
            for label_obj in labels_list:
                if not isinstance(label_obj, dict):
                    continue  # Skip if item in list is not a dictionary
                
                label_name_list = label_obj.get('timelinelabels', [])
                ranges = label_obj.get('ranges', [])

                if not label_name_list or not isinstance(label_name_list, list) or len(label_name_list) == 0:
                    continue  # Skip if no label name found
                
                # Get the primary label name (e.g., "Passive Wait", "Time")
                label_name = label_name_list[0]

                # --- Apply logic based on the label name ---

                if label_name == 'Time':
                    # Extract completion time from the 'start' frame
                    if ranges and ranges[0].get('start') is not None:
                        frame = ranges[0]['start']
                        # Convert frames to seconds (assuming 30 FPS)
                        new_row['Completion_Time_sec'] = float(frame) / 30.0
                
                elif label_name == 'Success':
                    # If "Success" label exists, mark task as successful
                    new_row['Task_Success'] = 1
                
                elif label_name == 'Passive Wait':
                    # Calculate total duration for all "Passive Wait" ranges
                    for r in ranges:
                        if r.get('start') is not None and r.get('end') is not None:
                            duration_frames = r['end'] - r['start']
                            # Add duration in seconds
                            new_row['Passive_Wait_sec'] += float(duration_frames) / 30.0
                            # Count each valid Passive Wait range as one occurrence
                            new_row['Binary_Passive_wait'] += 1
                
                # --- Handle all the _count columns ---
                # For count-based columns, we just increment by 1
                # for each time the label object appears.
                
                elif label_name == 'Safety Conflict':
                    new_row['Safety_Conflict_count'] += 1
                elif label_name == 'Safety Avoidance':
                    new_row['Safety_Avoidance_count'] += 1
                elif label_name == 'Redundant Retrieval':
                    new_row['Redundant_Retrieval_count'] += 1
                elif label_name == 'Task Model Uncertainty':
                    new_row['Task_Model_Uncertainty_count'] += 1
                elif label_name == 'Capability Miscalibration':
                    new_row['Capability_Miscalibration_count'] += 1
                elif label_name == 'Missed Grab':
                    new_row['Missed_Grab_count'] += 1
                elif label_name == 'Slippage':
                    new_row['Slippage_count'] += 1
        
        except json.JSONDecodeError:
            print(f"Warning: Skipping labels for row {index} (ID: {row.get('id')}) due to JSON decode error.", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Skipping labels for row {index} (ID: {row.get('id')}) due to an unexpected error: {e}", file=sys.stderr)

        # 4. Append the fully processed row to our list
        processed_data.append(new_row)

    # 5. Create the final DataFrame from the list of processed rows
    if not processed_data:
        print("Error: No data was processed.")
        return

    cleaned_df = pd.DataFrame(processed_data)

    # 6. Define the final column order to match your ideal file
    output_columns = [
        'PID', 'Condition', 'trial', 'Completion_Time_sec', 'Task_Success', 
        'Safety_Conflict_count', 'Safety_Avoidance_count', 'Passive_Wait_sec', 
        'Binary_Passive_wait',
        'Redundant_Retrieval_count', 'Task_Model_Uncertainty_count', 
        'Capability_Miscalibration_count', 'Missed_Grab_count', 'Slippage_count'
    ]
    
   

    # Reorder the DataFrame to match the ideal output
    cleaned_df = cleaned_df[output_columns]

    # Print videos where completion time is 0
    try:
        no_time_mask = cleaned_df['Completion_Time_sec'] == 0
        # Concatenate the original participant, condition, and trial values as strings
        id_df = cleaned_df.loc[no_time_mask, ['PID', 'Condition', 'trial']].astype(str)
        no_time_label = id_df.agg(''.join, axis=1).tolist()
        print("\nRows with no time label (Completion_Time_sec == 0) identified by participant+condition+trial:")
        print(no_time_label)
    except Exception as e:
        print(f"Warning while checking Completion_Time_sec for zeros: {e}", file=sys.stderr)

    # 7. Save the cleaned DataFrame to the output CSV file
    try:
        cleaned_df.to_csv(output_file, index=False)
        print(f"Successfully cleaned data and saved to {output_file}")
        
        # Print the head and info of the *cleaned* data for verification
        print("\n--- Head of cleaned data ---")
        print(cleaned_df.head().to_string())
        
        print("\n--- Info of cleaned data ---")
        buf = io.StringIO()
        cleaned_df.info(buf=buf)
        print(buf.getvalue())

    except Exception as e:
        print(f"Error saving file '{output_file}': {e}", file=sys.stderr)

# --- To run this script yourself ---
# 1. Place your raw CSV (e.g., "Miguel_(10%).csv") in the same directory.
# 2. Change the 'input_csv' and 'output_csv' variables below.
# 3. Run the script from your terminal: python to_long_JASP.py

if __name__ == "__main__":
    # Define the input and output filenames
    # You would change these to match your files
    input_csv = "rating_252_updated.csv"
    output_csv = "long_252_jasp.csv"
    
    print(f"Running cleaning script on '{input_csv}'...")
    clean_video_data(input_csv, output_csv)
    print("Cleaning script finished.")