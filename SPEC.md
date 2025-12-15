# Simple Columnar Format Specification (SCF)

## Overview

SCF is a binary, columnar file format designed for efficient storage and retrieval of tabular data. It supports integer, float, and string types with zlib compression.

## File Structure

The file consists of a **Global Header** followed by **Column Data Blocks**.

### 1. Global Header

The header is fixed-size (except for the schema definition) and contains metadata to locate column blocks.

| Field | Size (Bytes) | Type | Description |
| :--- | :--- | :--- | :--- |
| Magic Number | 4 | Bytes | ASCII string `PAR1` to identify the format. |
| Total Rows | 4 | UInt32 | Total number of rows in the table. |
| Column Count | 2 | UInt16 | Number of columns. |
| Schema Size | 4 | UInt32 | Size of the JSON schema string in bytes. |
| Schema Data | Variable | Bytes | JSON string describing column names and types. |
| Column Offsets | 4 * ColCount | UInt32[] | Array of file offsets pointing to the start of each Column Block. |

### 2. Column Data Block

Each column is stored contiguously.

| Field | Size (Bytes) | Type | Description |
| :--- | :--- | :--- | :--- |
| Compressed Size | 4 | UInt32 | Size of the compressed data block. |
| Uncompressed Size | 4 | UInt32 | Size of the data before compression. |
| Data | Variable | Bytes | Zlib-compressed binary data. |

### 3. Data Types and Encoding

Inside the compressed data block, values are packed tightly:

* **Int32:** 4 bytes, Little Endian.
* **Float64:** 8 bytes (Double precision), Little Endian.
* **String:** Variable length. Encoded as 4-byte Length (Int32) followed by UTF-8 bytes.
