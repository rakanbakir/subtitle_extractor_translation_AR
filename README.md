# Subtitle Processor

This project processes episodes by extracting English subtitles from MKV files and translating them to Arabic SRT files. The translation preserves the SRT structure, timestamps, and correct line order for multi-line speeches.

## Features

- Extract and filter tracks from MKV files using `mkvmerge` (keep only English audio/subtitles, exclude Russian)
- Extract subtitles to SRT format using `mkvextract`
- Translate English SRT to Arabic using local Hugging Face transformers model (Helsinki-NLP/opus-mt-en-ar)
- Group subtitle blocks by timestamp to merge overlapping lines
- Multi-threaded translation for improved speed
- Preserve SRT format and line count
- Skip already translated files to avoid re-processing

## Prerequisites

- Python 3.14
- `mkvmerge` and `mkvextract` (from MKVToolNix)
- Virtual environment with required packages

## Setup

1. Clone or download the project files.

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or manually:
   ```bash
   pip install transformers torch deep_translator
   ```

4. Ensure `mkvmerge` and `mkvextract` are installed on your system (available in MKVToolNix package).

## Project Structure

- `process_mkvs.py`: Script for batch processing MKV files to filter tracks (keep English, exclude Russian). Accepts an optional folder argument to specify the directory containing MKV files.
- `extract_subs.py`: Script to extract English subtitles from filtered MKV files to SRT format in a `subs/` subdirectory. Accepts an optional folder argument to specify the directory containing MKV files.
- `translate_srt.py`: Main translation script using local transformers model with multi-threading.
- `translate_srt_google.py`: Alternative translation script using Google Translate API (requires internet).
- `add_ar_subs.py`: Script to add Arabic SRT subtitles back into MKV files.
- `requirements.txt`: Python dependencies for the project.
- `S01/` to `S07/`: Directories for season folders (used for organization).

## Usage

### Process MKV Files

To filter MKV files in the current directory and subdirectories:
```bash
python3 process_mkvs.py
```

To filter MKV files in a specific folder and its subdirectories:
```bash
python3 process_mkvs.py S04/
```
This creates `_eng.mkv` versions with only English tracks.

### Extract Subtitles

To extract subtitles from processed MKV files in the current directory:
```bash
python3 extract_subs.py
```

To extract subtitles from MKV files in a specific folder:
```bash
python3 extract_subs.py S01/
```
This extracts English subtitles to `.en.srt` files in a `subs/` subdirectory within the specified folder.

### Translate SRT Files

To translate all SRT files in the `./` directory using local model:
```bash
python3 translate_srt.py
```

To translate using Google Translate API (faster but subject to rate limits):
```bash
python3 translate_srt_google.py
```

To translate SRT files in a specific season folder:
```bash
python3 translate_srt.py S01/
```

To translate a specific SRT file:
```bash
python3 translate_srt.py "S01/filename.en.srt"
```

The output will be Arabic SRT files with `.ar.srt` extension in the same directory. Already translated files are skipped.

### Add Arabic Subtitles to MKV

To add translated Arabic SRT files back into MKV files (batch mode):
```bash
python3 add_ar_subs.py
```

To add subtitles to a specific MKV file:
```bash
python3 add_ar_subs.py "path/to/filename.mkv"
```

This creates `filename_ar.mkv` files with the Arabic subtitles embedded and labeled as Arabic. The script looks for `filename.ar.srt` in the `subs` subdirectory of the MKV file's directory.

## How It Works

1. **Filtering**: `process_mkvs.py` uses `mkvmerge` to identify tracks and create new MKV files with only English audio/subtitles, excluding Russian tracks.

2. **Extraction**: `extract_subs.py` uses `mkvextract` to extract subtitle tracks from filtered MKV files into SRT format.

3. **Grouping**: Subtitle blocks with the same timestamp are grouped together to handle multi-line speeches.

4. **Translation**: The grouped text is translated as a single unit using the local Helsinki-NLP model, with lines separated by "LINE_BREAK_PLACEHOLDER".

5. **Reconstruction**: Translated text is split back into lines and SRT blocks are reassembled with original timestamps.

6. **Multi-threading**: Translation is processed concurrently using ThreadPoolExecutor (2 workers per file) and ProcessPoolExecutor (2 files in parallel) for better performance.

7. **Embedding**: `add_ar_subs.py` uses `mkvmerge` to add the Arabic SRT as a subtitle track labeled as Arabic into the MKV file.

## Notes

- Translation is done locally using a pre-trained model by default; no internet required after initial download.
- The Google Translate version requires internet and is subject to API rate limits.
- The script handles UTF-8 BOM in SRT files.
- Translation uses Modern Standard Arabic.
- Files are organized by season in `./` subfolders.
- The local model downloads automatically on first run (~300MB).

## Troubleshooting

- If model download fails, check internet connection.
- For Google Translate version: if translation fails, check internet connection and API limits.
- For BOM-related errors, the script automatically strips BOM characters.
- Adjust `max_workers` in scripts if needed, but defaults are optimized.
- Ensure MKVToolNix is installed for extraction scripts.