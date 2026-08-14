# tempconv-cli

Convert Celsius, Fahrenheit, and Kelvin values from the command line. Each conversion is stored in a local SQLite file, and the history can be printed or exported as CSV.

```sh
python src/tempconv.py 21C --to F
```

Use `--db` to choose a different database file. Print recent rows with `--history`, or export them with `--export-csv history.csv`.

Run the tests with `python -m unittest discover -s tests`.
