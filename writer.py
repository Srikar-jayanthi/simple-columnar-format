import struct
import json
import zlib
import io

# Constant identifier for our file format
MAGIC_NUMBER = b'PAR1'

class ColumnarWriter:
    def __init__(self, schema):
        self.schema = schema # List of {"name": "col1", "type": "int"}
        self.columns = {col['name']: [] for col in schema}
        self.row_count = 0

    def add_row(self, row_dict):
        self.row_count += 1
        for col in self.schema:
            name = col['name']
            value = row_dict.get(name)
            
            # Basic type conversion to ensure data integrity
            if col['type'] == 'int':
                self.columns[name].append(int(value))
            elif col['type'] == 'float':
                self.columns[name].append(float(value))
            else:
                self.columns[name].append(str(value))

    def write(self, filename):
        with open(filename, 'wb') as f:
            # --- 1. PREPARE HEADER DATA ---
            schema_json = json.dumps(self.schema).encode('utf-8')
            
            # Calculate where the offsets will sit
            # Magic(4) + RowCount(4) + ColCount(2) + SchemaSize(4) + SchemaData(N)
            header_offset_pos = 4 + 4 + 2 + 4 + len(schema_json)
            
            # Write Header Info
            f.write(MAGIC_NUMBER)
            f.write(struct.pack('<I', self.row_count))     # Total Rows (4 bytes)
            f.write(struct.pack('<H', len(self.schema)))   # Col Count (2 bytes)
            f.write(struct.pack('<I', len(schema_json)))   # Schema Size (4 bytes)
            f.write(schema_json)                           # Schema Data
            
            # Remember where we need to write the offsets later
            offsets_start_pos = f.tell()
            
            # Write dummy offsets (0) for now
            for _ in range(len(self.schema)):
                f.write(struct.pack('<I', 0))

            # --- 2. WRITE COLUMN BLOCKS ---
            actual_offsets = []
            
            for col in self.schema:
                name = col['name']
                dtype = col['type']
                data = self.columns[name]
                
                # Serialize Data into a buffer
                buffer = io.BytesIO()
                for item in data:
                    if dtype == 'int':
                        buffer.write(struct.pack('<i', item))
                    elif dtype == 'float':
                        buffer.write(struct.pack('<d', item))
                    elif dtype == 'string':
                        encoded = item.encode('utf-8')
                        buffer.write(struct.pack('<I', len(encoded)))
                        buffer.write(encoded)
                
                # Compress the buffer
                raw_bytes = buffer.getvalue()
                compressed_bytes = zlib.compress(raw_bytes)
                
                # Record the file position where this block starts
                actual_offsets.append(f.tell())
                
                # Write Block Header
                f.write(struct.pack('<I', len(compressed_bytes)))
                f.write(struct.pack('<I', len(raw_bytes)))
                f.write(compressed_bytes)

            # --- 3. FINALIZE HEADER ---
            # Go back to the header and write the actual offsets
            f.seek(offsets_start_pos)
            for offset in actual_offsets:
                f.write(struct.pack('<I', offset))