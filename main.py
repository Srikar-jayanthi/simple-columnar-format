import argparse
import csv
import sys
from writer import ColumnarWriter
from reader import ColumnarReader

def csv_to_custom(csv_path, out_path, schema_str):
    schema_parts = schema_str.split(',')
    schema = []
    for part in schema_parts:
        name, dtype = part.split(':')
        schema.append({"name": name, "type": dtype})

    writer = ColumnarWriter(schema)
    
    print(f"Reading {csv_path}...")
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            writer.add_row(row)
            
    print(f"Writing to {out_path}...")
    writer.write(out_path)
    print("Done.")

def custom_to_csv(custom_path, csv_path):
    reader = ColumnarReader(custom_path)
    
    data = {}
    print(f"Reading {custom_path}...")
    for col in reader.schema:
        print(f"Decoding column: {col['name']}")
        data[col['name']] = reader.read_column(col['name'])
    
    reader.close()
    
    print(f"Writing to {csv_path}...")
    with open(csv_path, 'w', newline='') as f:
        writer = csv.writer(f)
        headers = [col['name'] for col in reader.schema]
        writer.writerow(headers)
        
        for i in range(reader.total_rows):
            row = [data[h][i] for h in headers]
            writer.writerow(row)
    print("Done.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Columnar File Tool")
    subparsers = parser.add_subparsers(dest="command")

    p1 = subparsers.add_parser('pack', help='Convert CSV to Custom Format')
    p1.add_argument('csv_file', help='Input CSV file')
    p1.add_argument('out_file', help='Output binary file')
    p1.add_argument('--schema', required=True, help='Format: name:type,name:type')

    p2 = subparsers.add_parser('unpack', help='Convert Custom Format to CSV')
    p2.add_argument('bin_file', help='Input binary file')
    p2.add_argument('csv_file', help='Output CSV file')

    args = parser.parse_args()

    if args.command == 'pack':
        csv_to_custom(args.csv_file, args.out_file, args.schema)
    elif args.command == 'unpack':
        custom_to_csv(args.bin_file, args.csv_file)
    else:
        parser.print_help()