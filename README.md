# PRTG Traffic Peak Extractor

A simple Python script for extracting the highest daily **Traffic IN** and **Traffic OUT** values from a PRTG Historic Data CSV file.

## Features

- Filter data by selected dates
- Remove PRTG summary rows (Averages, Sums, etc.)
- Ignore empty or zero traffic values
- Find the highest Traffic IN and Traffic OUT for each day
- Export the summarized result into a new CSV file

## Project Structure

```
.
├── urutkan_datas_csv.py
├── README.md
└── .gitignore
```

## Requirements

- Python 3.10 or newer
- pandas

Install dependency:

```bash
pip install pandas
```

## Input

The script expects a PRTG Historic Data CSV file named:

```
historicdata.csv
```

Edit the list of dates inside the script:

```python
tanggal_input_user = """
1/1/2026
2/1/2026
3/1/2026
...
"""
```

## Run

```bash
python urutkan_datas_csv.py
```

## Output

The script generates:

```
rekap_tanggal_pilihan.csv
```

Example output:

| Tanggal | Traffic IN | Traffic OUT |
|---------|-----------|------------|
| 01/01/2026 | 2,45 | 1,87 |
| 02/01/2026 | 3,12 | 2,09 |

## Processing Flow

1. Load the PRTG Historic Data CSV.
2. Remove summary rows.
3. Filter the selected dates.
4. Convert traffic values into numeric format.
5. Find the maximum Traffic IN and Traffic OUT for each day.
6. Sort the results by date.
7. Export the summarized CSV.

## License

This project is released under the MIT License.