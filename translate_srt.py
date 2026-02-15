"""
Script to translate English SRT files to Arabic using local transformers model.
"""
import os
import time
import sys
import concurrent.futures
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-ar")
model = AutoModelForSeq2SeqLM.from_pretrained("Helsinki-NLP/opus-mt-en-ar")

def translate_text(text):
    if text.strip():
        try:
            inputs = tokenizer(text.strip(), return_tensors="pt", padding=True)
            outputs = model.generate(**inputs)
            result = tokenizer.decode(outputs[0], skip_special_tokens=True)
            return result if result else text.strip()
        except Exception as e:
            print(f"Error translating text: {e}")
            return text.strip()
    return ''

def process_group(group, timestamp):
    all_text_lines = []
    first_number = group[0][0]
    for number, text_lines in group:
        all_text_lines.extend(text_lines)
    
    # Join all text lines into one string with separator
    full_text = 'LINE_BREAK_PLACEHOLDER'.join(all_text_lines)
    
    # Translate the full text
    translated_full_text = translate_text(full_text)
    
    if translated_full_text is None:
        translated_full_text = full_text
    
    # Split back into lines
    translated_text_lines = translated_full_text.split('LINE_BREAK_PLACEHOLDER')
    
    # Ensure we have the same number of lines
    if len(translated_text_lines) != len(all_text_lines):
        # If split doesn't match, translate each line individually
        translated_text_lines = [translate_text(line) for line in all_text_lines]
    
    # Reconstruct block
    translated_block = first_number + '\n' + timestamp + '\n' + '\n'.join(translated_text_lines)
    return translated_block

def translate_srt(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove BOM if present
    content = content.lstrip('\ufeff')
    
    # Split into blocks
    blocks = content.strip().split('\n\n')
    
    # Group blocks by timestamp
    timestamp_groups = {}
    for block in blocks:
        lines = block.split('\n')
        if len(lines) < 3:
            continue
        number = lines[0]
        timestamp = lines[1]
        text_lines = lines[2:]
        if timestamp not in timestamp_groups:
            timestamp_groups[timestamp] = []
        timestamp_groups[timestamp].append((number, text_lines))
    
    translated_blocks = []
    total_groups = len(timestamp_groups)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        # Submit all tasks
        future_to_timestamp = {executor.submit(process_group, group, timestamp): timestamp for timestamp, group in timestamp_groups.items()}
        
        # Collect results in order of submission (approximate order)
        for future in concurrent.futures.as_completed(future_to_timestamp):
            translated_blocks.append(future.result())
            if len(translated_blocks) % 50 == 0:
                print(f"Processed {len(translated_blocks)}/{total_groups} groups...")
    
    # Sort the blocks by the number in the block to maintain order
    translated_blocks.sort(key=lambda x: int(x.split('\n')[0]))
    
    # Write to output
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(translated_blocks) + '\n')

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_folder = os.path.join(script_dir, 'only_english')
    
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if os.path.isdir(arg):
            folder = arg
            # Translate all files in the specified folder
            files = sorted([f for f in os.listdir(folder) if f.endswith('.en.srt')])
            file_pairs = [(os.path.join(folder, f), os.path.join(folder, f.replace('.en.srt', '.ar.srt'))) for f in files]
            print(f"Starting translation of {len(files)} files in {folder}...")
            start_time = time.time()
            with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
                futures = {executor.submit(translate_srt, inp, out): f for f, (inp, out) in zip(files, file_pairs)}
                for future in concurrent.futures.as_completed(futures):
                    filename = futures[future]
                    try:
                        future.result()
                        print(f"Done: {os.path.join(folder, filename.replace('.en.srt', '.ar.srt'))}")
                    except Exception as e:
                        print(f"Error translating {filename}: {e}")
            end_time = time.time()
            print(f"All translations completed in {end_time - start_time:.2f} seconds")
            return
        elif arg.endswith('.en.srt'):
            if os.path.isabs(arg) or os.path.exists(arg):
                input_file = arg
                output_file = arg.replace('.en.srt', '.ar.srt')
            else:
                folder = default_folder
                filename = arg
                input_file = os.path.join(folder, filename)
                output_file = os.path.join(folder, filename.replace('.en.srt', '.ar.srt'))
            if not os.path.exists(input_file):
                print(f"Error: File {input_file} does not exist")
                return
            print(f"Translating {os.path.basename(input_file)}...")
            start_time = time.time()
            translate_srt(input_file, output_file)
            end_time = time.time()
            print(f"Done: {output_file}")
            print(f"Translation completed in {end_time - start_time:.2f} seconds")
            return
        else:
            print("Error: Argument must be a directory or a .en.srt file")
            return
    
    # Default: translate all files in default folder
    folder = default_folder
    files = sorted([f for f in os.listdir(folder) if f.endswith('.en.srt')])
    file_pairs = [(os.path.join(folder, f), os.path.join(folder, f.replace('.en.srt', '.ar.srt'))) for f in files]
    print(f"Starting translation of {len(files)} files in {folder}...")
    start_time = time.time()
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(translate_srt, inp, out): f for f, (inp, out) in zip(files, file_pairs)}
        for future in concurrent.futures.as_completed(futures):
            filename = futures[future]
            try:
                future.result()
                print(f"Done: {os.path.join(folder, filename.replace('.en.srt', '.ar.srt'))}")
            except Exception as e:
                print(f"Error translating {filename}: {e}")
    end_time = time.time()
    print(f"All translations completed in {end_time - start_time:.2f} seconds")

if __name__ == '__main__':
    main()