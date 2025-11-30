# robot-learning-error-analysis

# Repository structure
```
robot-learning-error-analysis/
├── README.md
├── data_32_participants_long.csv
├── data_32_participants_wide.csv
├── hypothesis-testing/
│   ├── h1
│   ├── h2
│   └── h3
├── data-cleaning/
│   ├── spelling_and_PID.py
│   └── rating_252.csv
├── inter-rater-reliability/
│   ├── to_do.csv
│   ├── 
│   └── 
```



# spelling_and_PID.py

Purpose
- Sort data and correct "Sucess" → "Success" in videoLabels.

Usage
```
cd to data_cleaning
pip install pandas 
python spelling_and_PID.py
```

Files
- Input (default): rating_raw.csv
- Output (default): rating_raw.csv

Notes
- Run this before converting to JASP format (to_long_JASP.py.)
