#!/usr/bin/env python3
"""
Script to extract English subtitles from processed MKV files to SRT format.
Usage: python extract_subs.py [folder]
If no folder is provided, uses current directory.
"""
import os
import json
import subprocess
import sys

def extract_subs(file_path):
    # Get track info in JSON
    result = subprocess.run(['mkvmerge', '--identify', '--identification-format', 'json', file_path],
                            capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error identifying {file_path}: {result.stderr}")
        return

    data = json.loads(result.stdout)

    tracks = data['tracks']
    sub_track_id = None
    for track in tracks:
        if track['type'] == 'subtitles' and track['properties'].get('language') == 'eng':
            sub_track_id = track['id']
            break

    if sub_track_id is None:
        print(f"No English subtitle track found in {file_path}")
        return

    # Output file: in subs/ subdirectory, replace .mkv with .en.srt
    subs_dir = os.path.join(os.path.dirname(file_path), 'subs')
    os.makedirs(subs_dir, exist_ok=True)
    output_file = os.path.join(subs_dir, os.path.basename(file_path).replace('.mkv', '.en.srt'))

    # Extract
    cmd = ['mkvextract', 'tracks', file_path, f'{sub_track_id}:{output_file}']
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error extracting from {file_path}: {result.stderr}")
        return

    print(f"Extracted {output_file}")

def main():
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        folder = '.'
    
    if not os.path.isdir(folder):
        print(f"Error: {folder} is not a valid directory")
        return
    
    subs_dir = os.path.join(folder, 'subs')
    os.makedirs(subs_dir, exist_ok=True)
    
    for file in os.listdir(folder):
        if file.endswith('.mkv'):
            extract_subs(os.path.join(folder, file))

if __name__ == '__main__':
    main()