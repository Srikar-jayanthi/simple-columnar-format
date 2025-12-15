import struct
import json
import zlib
import io

MAGIC_NUMBER = b'PAR1'

class ColumnarReader:
    def __init__(self, filename):
        self.f = open(filename, 'rb')
        
        # --- PARSE HEADER ---
        self.magic = self.f.read(4)
        if self.magic != MAGIC_NUMBER:
            raise ValueError("Invalid file format: Magic number mismatch")
            
        self.total_rows = struct.unpack('<I', self.f.read(4))[0]
        self.col_count = struct.unpack('<H', self.f.read(2))[0]
        
        schema_len = struct.unpack('<I', self.f.read(4))[0]
        self.schema = json.loads(self.f.read(schema_len).decode('utf-8'))
        
        # Read the Offsets array
        self.offsets = []
        for _ in range(self.col_count):
            self.offsets.append(struct.unpack('<I', self.f.read(4))[0])

    def read_column(self, col_name):
        """
        Selectively reads and decompresses a single column.
        """
        # Find column definition and index
        try:
            col_idx = next(i for i, c in enumerate(self.schema) if c['name'] == col_name)
        except StopIteration:
            raise ValueError(f"Column {col_name} not found")
            
        col_def = self.schema[col_idx]
        offset = self.offsets[col_idx]
        
        # --- SELECTIVE SEEK ---
        # Jump directly to the column data, skipping everything else
        self.f.seek(offset)
        
        # Read Block Header
        comp_size = struct.unpack('<I', self.f.read(4))[0]
        uncomp_size = struct.unpack('<I', self.f.read(4))[0]
        
        # Read & Decompress
        compressed_data = self.f.read(comp_size)
        raw_data = zlib.decompress(compressed_data)
        
        # Parse Values
        result = []
        buffer = io.BytesIO(raw_data)
        
        for _ in range(self.total_rows):
            if col_def['type'] == 'int':
                val = struct.unpack('<i', buffer.read(4))[0]
                result.append(val)
            elif col_def['type'] == 'float':
                val = struct.unpack('<d', buffer.read(8))[0]
                result.append(val)
            elif col_def['type'] == 'string':
                length = struct.unpack('<I', buffer.read(4))[0]
                val = buffer.read(length).decode('utf-8')
                result.append(val)
                
        return result

    def close(self):
        self.f.close()