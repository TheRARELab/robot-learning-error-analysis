# Repository structure

```
robot-learning-error-analysis/
├── README.md
├── data_cleaning/
│   ├── clean_raw_data.py          
│   ├── to_long_JASP.py         
│   ├── to_wide_JASP.py              
│   ├── test_9_raw.csv                 # Test (9 runs, all error types)
│   ├── test_9_participants_long.csv   # Test output
│   └── rating_raw.csv                 # Raw input CSV
├── data_32_participants_long.csv      # Cleaned long format 
├── data_32_participants_wide.csv      # Cleaned Wide format(JASP)
```

## Scripts in data-cleaning Pipeline

1. **spelling_and_PID.py** — Parse filename (PPCR format), extract participant/condition/run, fix label misspellings
2. **to_long_JASP.py** — Convert raw JSON labels to trial-level metrics (Success, Incidents, Time)
3. **to_wide_JASP.py** — Convert long format to wide (one row per participant) for JASP

### Usage
```bash
python data_cleaning/spelling_and_PID.py
python data_cleaning/to_long_JASP.py
python data_cleaning/to_wide_JASP.py
```

### Outputs
- `data_32_participants_long.csv` — Trial-level data with all error/success metrics
- `data_32_participants_wide.csv` — Aggregated by participant, ready for JASP