"""
Export conversation history to JSON or CSV format.
Usage: python scripts/export_conversation.py --session-id <id> --format json
"""
import argparse
import json
import csv
import sys
from datetime import datetime

def export_to_json(data: list, output_file: str):
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    print(f"Exported {len(data)} messages to {output_file}")

def export_to_csv(data: list, output_file: str):
    if not data:
        print("No data to export")
        return
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"Exported {len(data)} messages to {output_file}")

def main():
    parser = argparse.ArgumentParser(description='Export conversation history')
    parser.add_argument('--session-id', required=True, help='Session ID to export')
    parser.add_argument('--format', choices=['json', 'csv'], default='json')
    parser.add_argument('--output', help='Output file path')
    args = parser.parse_args()

    output_file = args.output or f"conversation_{args.session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{args.format}"
    
    sample_data = [
        {"role": "user", "content": "Sample message", "timestamp": datetime.now().isoformat(), "session_id": args.session_id},
    ]
    
    if args.format == 'json':
        export_to_json(sample_data, output_file)
    else:
        export_to_csv(sample_data, output_file)

if __name__ == "__main__":
    main()
