#!/usr/bin/env python3
"""
Script to add Arabic SRT subtitles back into MKV files.
"""
import os
import subprocess
import argparse

def add_ar_sub_to_mkv(mkv_file, srt_file):
    # Output file: add _ar before .mkv
    base = os.path.splitext(mkv_file)[0]
    output_file = base + '_ar.mkv'
    
    # Add the Arabic subtitle track
    cmd = ['mkvmerge', '-o', output_file, mkv_file, '--language', '0:ara', '--track-name', '0:Arabic', srt_file]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error adding subtitle to {mkv_file}: {result.stderr}")
        return
    
    print(f"Added Arabic subtitles to {output_file}")

def main():
    parser = argparse.ArgumentParser(description='Add Arabic SRT subtitles to MKV files')
    parser.add_argument('mkv_file', nargs='?', help='Specific MKV file to process (optional for batch mode)')
    args = parser.parse_args()

    if args.mkv_file:
        mkv_file = args.mkv_file
        if not os.path.exists(mkv_file):
            print(f"Error: File {mkv_file} does not exist")
            return
        if not mkv_file.endswith('.mkv'):
            print("Error: File must be a .mkv file")
            return
        # Find corresponding .ar.srt in the subs subdirectory of the MKV's directory
        base = os.path.splitext(os.path.basename(mkv_file))[0]
        mkv_dir = os.path.dirname(mkv_file)
        srt_file = os.path.join(mkv_dir, 'subs', base + '.ar.srt')
        if not os.path.exists(srt_file):
            print(f"No Arabic SRT found for {mkv_file}")
            return
        add_ar_sub_to_mkv(mkv_file, srt_file)
    else:
        # Batch mode: walk through directories
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.mkv'):
                    mkv_path = os.path.join(root, file)
                    # Look for corresponding .ar.srt in the subs subdirectory
                    srt_file = file.replace('.mkv', '.ar.srt')
                    srt_path = os.path.join(root, 'subs', srt_file)
                    if os.path.exists(srt_path):
                        add_ar_sub_to_mkv(mkv_path, srt_path)
                    else:
                        print(f"No Arabic SRT found for {mkv_path}")

if __name__ == '__main__':
    main()