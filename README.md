# robot-learning-error-analysis

# Repository structure
```
robot-learning-error-analysis/
├── README.md
├── data_32_participants.csv
├── hypothesis-testing/
│   ├── h1
│   ├── h2
│   └── h3
├── data-cleaning/
│   ├── spelling_and_PID.py
│   ├── rating_252_updated.csv
│   └── rating_252.csv
├── inter-rater-reliability/
│   ├── 
│   ├── 
│   └── 
```



# spelling_and_PID.py

Purpose
- Fix participant IDs and correct "Sucess" → "Success" in videoLabels.

Usage
```
cd to data_cleaning
pip install pandas 
python spelling_and_PID.py
```

Files
- Input (default): rating_252.csv
- Output (default): rating_252_updated.csv

Notes
- Run this before converting to JASP format (to_long_JASP.py.)
