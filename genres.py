#!/usr/bin/env python3
"""
QUICK GENRE LIST
"""

import pandas as pd


def quick_genre_list(csv_file_path):
    df = pd.read_csv(csv_file_path)
    genre_col = "Genre"

    if genre_col not in df.columns:
        print(f"Error: Column '{genre_col}' not found")
        return

    genres = df[genre_col].dropna().unique()
    genre_counts = df[genre_col].value_counts()

    print("ALL GENRES (by frequency):")
    print("=" * 30)
    for genre, count in genre_counts.items():
        print(f"'{genre}': {count} songs")


# Usage
csv_path = "/Users/tiffany/Desktop/archive (1)/spotify_dataset.csv"  # ⬅️ CHANGE THIS
quick_genre_list(csv_path)