# Mini SQL Engine

Retained academic Python implementation of CSV parsing, column-oriented storage, projection, filtering, aggregation, joins, and basic SQL parsing. No database server or pandas is required for the core engine.

Use `python app.py` for the command-line entry point. `test.py` contains demonstration/validation cases; inspect its file paths and provide the expected inputs before running. It is not a portable, fully isolated automated test suite. Original data are available in the existing [source and data download](https://ruilin-hu-portfolio.vercel.app/downloads/mini-sql-engine-with-data.zip).

The [browser demo](https://ruilin-hu-portfolio.vercel.app/demos/mini-sql-engine) shows prepared outputs, not live execution of this Python engine. The implementation is educational, not production-complete SQL; boolean clauses, ordering, limits and parsing have known limitations.
