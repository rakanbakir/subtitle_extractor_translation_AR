#!/usr/bin/env python3
"""
Script to process MKV files by filtering tracks to keep only English audio and subtitles, excluding Russian.
Usage: python process_mkvs.py [folder]
If no folder is provided, processes the current directory and subdirectories.
"""
import os
import json
import subprocess
import tempfile
import shutil
import sys

def process_mkv(file_path):
    # Get track info in JSON
    result = subprocess.run(['mkvmerge', '--identify', '--identification-format', 'json', file_path],
                            capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error identifying {file_path}: {result.stderr}")
        return

    data = json.loads(result.stdout)

    tracks = data['tracks']
    exclude_ids = []
    eng_audio_ids = []
    eng_sub_ids = []

    for track in tracks:
        lang = track['properties'].get('language', '')
        track_id = track['id']
        track_type = track['type']

        if lang == 'rus':
            exclude_ids.append(str(track_id))
        elif lang == 'eng':
            if track_type == 'audio':
                eng_audio_ids.append(track_id)
            elif track_type == 'subtitles':
                eng_sub_ids.append(track_id)

    if not exclude_ids and not eng_audio_ids and not eng_sub_ids:
        print(f"No changes needed for {file_path}")
        return

    # Construct command
    output_file = os.path.join(os.path.dirname(file_path), os.path.basename(file_path).replace('.mkv', '_eng.mkv'))
    cmd = ['mkvmerge', '-o', output_file]

    # Include only eng audio
    if eng_audio_ids:
        cmd.extend(['-a', ','.join(map(str, eng_audio_ids))])

    # Include only eng subs
    if eng_sub_ids:
        cmd.extend(['-s', ','.join(map(str, eng_sub_ids))])

    # Set default for output tracks: audio 1, subs 2
    if eng_audio_ids:
        cmd.extend(['--default-track', '1:yes'])

    if eng_sub_ids:
        cmd.extend(['--default-track', '2:yes'])

    cmd.append(file_path)

    # Run the command
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error processing {file_path}: {result.stderr}")
        return

    print(f"Created {output_file}")

def main():
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        folder = '.'
    
    if not os.path.isdir(folder):
        print(f"Error: {folder} is not a valid directory")
        return
    
    for root, dirs, files in os.walk(folder):
        for file in files:
            if file.endswith('.mkv'):
                process_mkv(os.path.join(root, file))

if __name__ == '__main__':
    main()