import pandas as pd
import numpy as np
import sys

"""
    This script transforms the Long format CSV (trial-level) into the Wide format 
    required for JASP Paired T-Tests and Repeated Measures ANOVA.
    
    Transformations applied based on the paper's methodology:
    1. Safety: Calculates 'Has_Incident' (binary) if any conflict/avoidance/redundancy occurred.
    2. Time: Filters 0s and applies Log transformation (ln).
    3. Aggregation: Averages metrics per Participant & Condition.

"""

def main():
    # --- To run this script yourself ---
    # 1. Place your long format CSV in the same directory.
    # 2. Change the 'input_file' and 'output_file' variables below.
    # 3. Run the script from your terminal: python to_wide_JASP.py

    input_file = "data_32_participants_long.csv"
    output_file = "data_32_participants_wide.csv"
    print(f"Running transformation script on '{input_file}'...")

    try:
        # Load the long format data
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return
    except Exception as e:
        print(f"Error reading CSV '{input_file}': {e}")
        return

    # --- 1. Define Safety Incidents ---
    # The paper defines incidents as simultaneous access, redundant retrievals, or space conflicts
    try:
        df['Total_Incidents'] = (
            df['Safety_Conflict_count'] + 
            df['Redundant_Retrieval_count'] + 
            df['Safety_Avoidance_count']
        )
        # Create binary flag: Did an incident occur in this trial? (1 = Yes, 0 = No)
        df['Has_Incident'] = (df['Total_Incidents'] > 0).astype(int)
    except KeyError as e:
        print(f"Error: Missing expected column for safety calculation: {e}", file=sys.stderr)
        return

    # --- 2. Transform Time ---
    # The paper analyzes "log-transformed completion times"
    # Filter out 0.0 times (invalid/missing) before log transform to avoid -inf errors
    df_time = df[df['Completion_Time_sec'] > 0].copy()
    df_time['Log_Time'] = np.log(df_time['Completion_Time_sec'])

    # --- 3. Aggregate by Participant and Condition ---
    print("Aggregating data by Participant and Condition...")
    
    # Success and Safety use the full dataset (including trials with 0 time if relevant)
    agg_metrics = df.groupby(['PID', 'Condition']).agg({
        'Task_Success': 'mean',    # Proportion of success
        'Has_Incident': 'mean'     # Proportion of trials with incident
    }).reset_index()

    # Time uses the filtered dataset (valid times only)
    agg_time = df_time.groupby(['PID', 'Condition'])['Log_Time'].mean().reset_index()

    # Merge the metrics back together
    df_agg = pd.merge(agg_metrics, agg_time, on=['PID', 'Condition'], how='left')

    
    
    # We want columns like: Success_Human, Success_ACT, Success_Diffusion
    df_wide = df_agg.pivot(index='PID', columns='Condition', 
                           values=['Task_Success', 'Has_Incident', 'Log_Time'])

    # Flatten the column names (e.g., ('Task_Success', 'Human-ACT') -> 'Task_Success_ACT')
    # We replace 'Human-' with nothing to keep names shorter
    df_wide.columns = [f"{col[0]}_{col[1].replace('Human-', '')}" for col in df_wide.columns]
    
    # Reset index so PID becomes a normal column
    df_wide = df_wide.reset_index()

    # Rename 'Human-Human' derived columns to just 'Human' for clarity
    df_wide.columns = df_wide.columns.str.replace('Human-Human', 'Human')

    # Reorder columns: PID, then Task_Success (Human, ACT, Diffusion),
    # then Has_Incident (Human, ACT, Diffusion), then Log_Time (Human, ACT, Diffusion)
    cond_order = ['Human', 'ACT', 'Diffusion']
    metrics = ['Task_Success', 'Has_Incident', 'Log_Time']
    desired_order = ['PID'] + [f"{m}_{c}" for m in metrics for c in cond_order]

    # Keep only columns that exist, in the desired order
    final_cols = [c for c in desired_order if c in df_wide.columns]
    df_wide = df_wide[final_cols]

    # --- 5. Save Output ---
    try:
        df_wide.to_csv(output_file, index=False)
        print(f"Successfully transformed data and saved to {output_file}")
        
    except Exception as e:
        print(f"Error saving file '{output_file}': {e}", file=sys.stderr)

if __name__ == '__main__':
    main()