# Simple Columnar File Format (SCF)

## Project Overview

This project implements a custom binary columnar file format (`.scf`) from scratch. It is designed to demonstrate low-level data engineering concepts, including:

- **Binary File Layout Design**: Defining a custom spec for efficient data storage.
- **Columnar Storage**: Storing data by column rather than by row to optimize analytical queries.
- **Zlib Compression**: Compressing each column block individually to save space.
- **Selective Column Reading**: The ability to "seek" directly to specific column data without reading the entire file, significantly improving read performance for large datasets.

## File Structure

* **`SPEC.md`**: The formal specification document describing the binary layout (Headers, Offsets, Data Types).
- **`main.py`**: The Command Line Interface (CLI) tool used to convert files.
- **`writer.py`**: The core logic for serializing CSV data into the custom binary format.
- **`reader.py`**: The core logic for parsing the binary format and reconstructing data.
- **`requirements.txt`**: List of dependencies (only standard Python libraries are used).

## Prerequisites

* Python 3.x
- No external libraries are required (uses standard `struct`, `zlib`, `json`, `csv`, `io`).

## Usage

### 1. Converting CSV to Custom Binary (Pack)

To convert a standard CSV file into the `.scf` columnar format, use the `pack` command. You must provide the schema (column names and types).

**Syntax:**
python main.py pack <input_csv> <output_scf> --schema "<col1>:<type>,<col2>:<type>"

**Example:**
python main.py pack data.csv data.scf --schema "id:int,name:string,salary:float"

### 2. Converting Custom Binary to CSV (Unpack)

To convert the binary file back into a readable CSV format, use the `unpack` command. This demonstrates the reader's ability to parse the file and reconstruct the table.

**Syntax:**
python main.py unpack <input_scf> <output_csv>

**Example:**
python main.py unpack data.scf output.csv

## How It Works

1. **Writer**: Reads the CSV row by row, segregates data into separate buffers for each column, compresses them using `zlib`, and writes them to the file with a metadata header.
2. **Reader**: Reads the global header to find the byte offset of each column. It then jumps (seeks) directly to the required column block, decompresses it, and parses the values.

## Testing

To verify the integrity of the format:

1. Create a `data.csv` with sample data.
2. Run the **Pack** command.
3. Run the **Unpack** command to a new file (e.g., `output.csv`).
4. Compare `data.csv` and `output.csv` to ensure they are identical.
