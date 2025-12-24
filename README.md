# Subtitle Merger - Fix Incomplete Sentences

A Python script that automatically merges subtitle entries from YouTube auto-generated subtitles when they don't form complete sentences. This tool processes both SRT and VTT subtitle formats.

## Problem

YouTube's auto-generated subtitles often break sentences mid-way, creating multiple subtitle entries for a single sentence. For example:

```
1
00:00:06,720 --> 00:00:11,120
Welcome back to Podcast and Chill. I'm

2
00:00:10,160 --> 00:00:12,320
Gwen.
```

This script automatically merges such incomplete sentences into complete ones:

```
1
00:00:06,720 --> 00:00:12,320
Welcome back to Podcast and Chill. I'm Gwen.
```

## Features

- ✅ Supports both **SRT** and **VTT** subtitle formats
- ✅ Automatically detects incomplete sentences (not ending with `.`, `!`, or `?`)
- ✅ Merges subtitles until a complete sentence is found
- ✅ Preserves original timestamps (spans from first to last merged entry)
- ✅ Batch processes all subtitle files in the input folder
- ✅ Maintains original file names in the output folder

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## Installation

1. Clone or download this repository
2. Ensure Python 3.6+ is installed on your system
3. No additional packages need to be installed

## Usage

### Step 1: Prepare Your Subtitle Files

1. Create an `input` folder in the project directory (if it doesn't exist)
2. Place your subtitle files (`.srt` or `.vtt`) in the `input` folder
3. You can process multiple files at once

```
subtitle-merger/
├── input/
│   ├── video1.srt
│   ├── video2.vtt
│   └── video3.srt
├── merge_subtitles.py
└── README.md
```

### Step 2: Run the Script

Open a terminal/command prompt in the project directory and run:

```bash
python merge_subtitles.py
```

### Step 3: Check the Results

The processed subtitle files will be saved in the `output` folder with the same names as the original files:

```
subtitle-merger/
├── input/
│   └── video1.srt
├── output/
│   └── video1.srt  (merged version)
└── merge_subtitles.py
```

## How It Works

1. **Detection**: The script identifies incomplete sentences by checking if a subtitle entry ends with sentence-ending punctuation (`.`, `!`, or `?`)

2. **Merging**: If a subtitle doesn't end with proper punctuation, it merges it with the next subtitle(s) until a complete sentence is found

3. **Timestamp Preservation**: The merged subtitle's timestamp spans from the first entry's start time to the last merged entry's end time

4. **Format Preservation**: 
   - SRT files maintain comma-separated milliseconds (`00:00:06,720`)
   - VTT files maintain period-separated milliseconds (`00:00:06.720`)

## Example

### Before (Original YouTube Subtitles):
```
1
00:00:12,320 --> 00:00:19,600
>> So, has this ever happened to you? Your

2
00:00:15,759 --> 00:00:21,600
head feels heavy. Your mind is slow. You

3
00:00:19,600 --> 00:00:24,000
don't want to react to anything.
```

### After (Merged):
```
1
00:00:12,320 --> 00:00:24,000
>> So, has this ever happened to you? Your head feels heavy. Your mind is slow. You don't want to react to anything.
```

## Output

The script provides detailed progress information:

```
Found 2 subtitle file(s) to process.

Processing: video1.srt
  Parsing video1.srt...
  Found 441 subtitle entries.
  Merged into 161 subtitle entries.
  Saved to video1.srt

Processing: video2.vtt
  Parsing video2.vtt...
  Found 441 subtitle entries.
  Merged into 161 subtitle entries.
  Saved to video2.vtt

Processing complete! 2/2 file(s) processed successfully.
Output files saved to 'output' folder.
```

## Troubleshooting

### "Input folder not found"
- Make sure you've created an `input` folder in the same directory as the script
- Ensure the folder name is exactly `input` (lowercase)

### "No subtitle files found"
- Check that your files have `.srt` or `.vtt` extensions
- Ensure the files are in the `input` folder, not the root directory

### Encoding Issues
- The script uses UTF-8 encoding for reading and writing files
- If you encounter encoding errors, ensure your subtitle files are saved in UTF-8 format

## Notes

- The script creates the `output` folder automatically if it doesn't exist
- Original files in the `input` folder are never modified
- If a file with the same name exists in the `output` folder, it will be overwritten
- Empty subtitle entries are automatically skipped

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Feel free to submit issues or pull requests if you find bugs or want to add new features!

