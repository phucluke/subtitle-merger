#!/usr/bin/env python3
"""
Script to merge subtitle entries that don't end with a complete sentence.
Detects incomplete sentences (not ending with . ! ?) and merges them with the next subtitle.
Supports both SRT and VTT subtitle formats.
"""

import re
import sys
import os
from pathlib import Path


def parse_srt(content):
    """Parse SRT file content into a list of subtitle entries."""
    entries = []
    # Split by double newlines to get individual subtitle blocks
    blocks = re.split(r'\n\s*\n', content.strip())
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 2:
            continue
        
        # First line is the entry number (skip it)
        # Second line is the timestamp
        timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})', lines[1])
        if not timestamp_match:
            # Try second line if first line is not a number
            if len(lines) >= 2:
                timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})', lines[0])
                if timestamp_match:
                    start_time = timestamp_match.group(1)
                    end_time = timestamp_match.group(2)
                    text = ' '.join(lines[1:]).strip()
                else:
                    continue
            else:
                continue
        else:
            start_time = timestamp_match.group(1)
            end_time = timestamp_match.group(2)
            # Remaining lines are the subtitle text
            text = ' '.join(lines[2:]).strip()
        
        if text:  # Only add if there's text
            entries.append({
                'start': start_time,
                'end': end_time,
                'text': text
            })
    
    return entries


def parse_vtt(content):
    """Parse VTT file content into a list of subtitle entries."""
    entries = []
    lines = content.split('\n')
    
    i = 0
    # Skip header (WEBVTT line and any metadata)
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('WEBVTT') or line.startswith('NOTE') or not line:
            i += 1
            continue
        # Check if it's a timestamp line
        timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{3})', line)
        if timestamp_match:
            start_time = timestamp_match.group(1)
            end_time = timestamp_match.group(2)
            # Collect text lines until next timestamp or empty line
            text_lines = []
            i += 1
            while i < len(lines):
                next_line = lines[i].strip()
                if not next_line:
                    break
                # Check if next line is a timestamp (new entry)
                if re.match(r'\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,\.]\d{3}', next_line):
                    break
                text_lines.append(next_line)
                i += 1
            
            text = ' '.join(text_lines).strip()
            if text:
                entries.append({
                    'start': start_time,
                    'end': end_time,
                    'text': text
                })
        else:
            i += 1
    
    return entries


def normalize_time_format(time_str, target_format):
    """Normalize time format between SRT (comma) and VTT (period)."""
    if target_format == 'srt':
        return time_str.replace('.', ',')
    else:  # vtt
        return time_str.replace(',', '.')


def is_complete_sentence(text):
    """Check if text ends with a sentence-ending punctuation."""
    text = text.strip()
    if not text:
        return False
    
    # Check if it ends with sentence-ending punctuation
    return text[-1] in '.!?'


def merge_subtitles(entries):
    """Merge subtitle entries that don't end with complete sentences."""
    merged = []
    i = 0
    
    while i < len(entries):
        current = entries[i]
        merged_text = current['text']
        start_time = current['start']
        end_time = current['end']
        j = i + 1
        
        # Keep merging with next entries until we find a complete sentence
        while j < len(entries) and not is_complete_sentence(merged_text):
            next_entry = entries[j]
            # Merge the text
            merged_text = merged_text + ' ' + next_entry['text']
            # Update end time to the last merged entry's end time
            end_time = next_entry['end']
            j += 1
        
        # Add the merged entry
        merged.append({
            'start': start_time,
            'end': end_time,
            'text': merged_text.strip()
        })
        
        i = j
    
    return merged


def format_srt(entries):
    """Format subtitle entries back into SRT format."""
    output = []
    
    for i, entry in enumerate(entries, start=1):
        start_time = normalize_time_format(entry['start'], 'srt')
        end_time = normalize_time_format(entry['end'], 'srt')
        output.append(str(i))
        output.append(f"{start_time} --> {end_time}")
        output.append(entry['text'])
        output.append('')  # Blank line between entries
    
    return '\n'.join(output)


def format_vtt(entries):
    """Format subtitle entries back into VTT format."""
    output = ['WEBVTT', '']  # VTT header
    
    for entry in entries:
        start_time = normalize_time_format(entry['start'], 'vtt')
        end_time = normalize_time_format(entry['end'], 'vtt')
        output.append(f"{start_time} --> {end_time}")
        output.append(entry['text'])
        output.append('')  # Blank line between entries
    
    return '\n'.join(output)


def process_subtitle_file(input_path, output_path):
    """Process a single subtitle file."""
    file_ext = input_path.suffix.lower()
    
    # Read input file
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"  Error reading file: {e}")
        return False
    
    # Parse based on file extension
    print(f"  Parsing {input_path.name}...")
    if file_ext == '.srt':
        entries = parse_srt(content)
        format_func = format_srt
    elif file_ext == '.vtt':
        entries = parse_vtt(content)
        format_func = format_vtt
    else:
        print(f"  Unsupported file format: {file_ext}")
        return False
    
    if not entries:
        print(f"  Warning: No subtitle entries found in {input_path.name}")
        return False
    
    print(f"  Found {len(entries)} subtitle entries.")
    
    # Merge incomplete sentences
    merged_entries = merge_subtitles(entries)
    print(f"  Merged into {len(merged_entries)} subtitle entries.")
    
    # Format and write output
    output_content = format_func(merged_entries)
    
    try:
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_content)
        print(f"  Saved to {output_path.name}")
        return True
    except Exception as e:
        print(f"  Error writing file: {e}")
        return False


def main():
    input_folder = Path('input')
    output_folder = Path('output')
    
    # Check if input folder exists
    if not input_folder.exists():
        print(f"Error: Input folder '{input_folder}' not found.")
        print("Please create an 'input' folder and place your subtitle files there.")
        sys.exit(1)
    
    # Find all subtitle files
    subtitle_files = []
    for ext in ['.srt', '.vtt']:
        subtitle_files.extend(input_folder.glob(f'*{ext}'))
    
    if not subtitle_files:
        print(f"No subtitle files (.srt or .vtt) found in '{input_folder}' folder.")
        sys.exit(1)
    
    print(f"Found {len(subtitle_files)} subtitle file(s) to process.\n")
    
    # Process each file
    success_count = 0
    for input_file in subtitle_files:
        print(f"Processing: {input_file.name}")
        output_file = output_folder / input_file.name
        
        if process_subtitle_file(input_file, output_file):
            success_count += 1
        print()
    
    print(f"Processing complete! {success_count}/{len(subtitle_files)} file(s) processed successfully.")
    print(f"Output files saved to '{output_folder}' folder.")


if __name__ == '__main__':
    main()
