import concurrent.futures
import os

from tqdm import tqdm

from .analyzer import analyze_audio
from .config import AUDIO_DIR, DATA_DIR
from .storage import assign_ids, save_index, save_track


def process_files():
    files = sorted(f for f in os.listdir(AUDIO_DIR) if f.lower().endswith((".mp3", ".wav")))
    if not files:
        print(f"No audio files found in directory: {AUDIO_DIR}")
        return []

    print(f"Found {len(files)} audio files in directory: {AUDIO_DIR}")
    ids = assign_ids(files)
    entries = []

    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = {executor.submit(analyze_audio, os.path.join(AUDIO_DIR, filename)): filename for filename in files}
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(futures), desc="Analyzing audio files"):
            filename = futures[future]
            try:
                meta, features = future.result()
            except Exception as e:
                print(f"Error analyzing {filename}: {e}")
                continue
            entries.append(save_track(ids[filename], filename, meta, features))

    return entries


def main():
    if not os.path.isdir(AUDIO_DIR):
        print(f"Directory {AUDIO_DIR} does not exist.")
    else:
        entries = process_files()
        if entries:
            save_index(entries)
            print(f"Audio analysis completed. Results are saved in {DATA_DIR}/")