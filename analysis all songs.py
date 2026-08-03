#!/usr/bin/env python3
"""
EMPATH ANALYSIS FOR SPECIFIC GENRES - ALL SONGS
Excludes songs with multiple target genres, analyzes positive/negative emotion + top 10 categories
Analyzes ALL songs (no sampling)
"""

import pandas as pd
from empath import Empath
import os


def analyze_specific_genres_all_songs(csv_file_path):
    """
    Analyze specific genres separately, excluding songs with multiple target genres
    Analyzes ALL songs (no sampling)
    """
    print(f"Analyzing specific genres in: {csv_file_path}")
    print("=" * 60)

    # Load the CSV file
    try:
        df = pd.read_csv(csv_file_path)
        print(f"✅ Successfully loaded CSV")
        print(f"   Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    except Exception as e:
        print(f"❌ Error loading CSV: {e}")
        return

    # Use your specified column names
    genre_col = "Genre"
    lyrics_col = "text"

    # Verify columns exist
    if genre_col not in df.columns:
        print(f"❌ Genre column '{genre_col}' not found")
        return
    if lyrics_col not in df.columns:
        print(f"❌ Lyrics column '{lyrics_col}' not found")
        return

    # Target genres to analyze
    target_genres = ["hip hop", "pop", "rock", "jazz", "blues", "folk", "country", "soul", "electronic", "reggae"]

    print(f"Target genres: {', '.join(target_genres)}")
    print(f"Excluding songs with multiple target genres")
    print(f"Analyzing ALL songs (no sampling)")

    # Clean data
    df_clean = df[[genre_col, lyrics_col]].dropna()
    df_clean = df_clean[df_clean[lyrics_col].astype(str).str.len() > 20]
    print(f"Cleaned data: {len(df_clean)} rows")

    # Initialize Empath
    analyzer = Empath()

    # Define emotion categories and categories to exclude from top 10
    emotion_categories = ['positive_emotion', 'negative_emotion']
    exclude_from_top = emotion_categories + []  # Add any others you want to exclude

    all_results = []
    genre_stats = []

    for target_genre in target_genres:
        print(f"\n🎵 Analyzing: {target_genre.upper()}")
        print("-" * 40)

        # Filter songs that contain ONLY this target genre (not multiple target genres)
        def contains_only_target_genre(genre_string):
            if pd.isna(genre_string):
                return False

            genre_str = str(genre_string).lower()

            # Check if this song contains the target genre
            has_target = target_genre in genre_str

            # Check if this song contains ANY OTHER target genres
            other_targets = [g for g in target_genres if g != target_genre]
            has_other_targets = any(other_g in genre_str for other_g in other_targets)

            return has_target and not has_other_targets

        # Apply the filter
        genre_data = df_clean[df_clean[genre_col].apply(contains_only_target_genre)]

        if len(genre_data) == 0:
            print(f"   ⚠️  No songs found with only '{target_genre}' genre")
            genre_stats.append({
                'genre': target_genre,
                'songs_analyzed': 0,
                'positive_emotion': 0,
                'negative_emotion': 0,
                'status': 'No songs found'
            })
            continue

        print(f"   Found {len(genre_data)} songs with only '{target_genre}' genre")
        print(f"   Analyzing ALL {len(genre_data)} songs...")

        # Use ALL songs (no sampling)
        genre_lyrics = genre_data[lyrics_col]

        # Combine lyrics and analyze
        combined_text = ' '.join(genre_lyrics.astype(str))
        analysis = analyzer.analyze(combined_text, normalize=True)

        # Get emotion scores
        positive_emotion = analysis.get('positive_emotion', 0)
        negative_emotion = analysis.get('negative_emotion', 0)

        print(f"   😊 Positive emotion: {positive_emotion:.4f}")
        print(f"   😞 Negative emotion: {negative_emotion:.4f}")
        print(
            f"   😊/😞 Ratio: {positive_emotion / negative_emotion:.2f}" if negative_emotion > 0 else "   😊/😞 Ratio: N/A")

        # Get top 10 categories (excluding emotions)
        categories_to_analyze = {k: v for k, v in analysis.items() if k not in exclude_from_top}
        top_categories = sorted(categories_to_analyze.items(), key=lambda x: x[1], reverse=True)[:10]

        print(f"   📈 Top categories (excluding emotions):")
        for rank, (category, score) in enumerate(top_categories[:5], 1):  # Show top 5 in console
            print(f"      {rank}. {category}: {score:.4f}")

        # Store results
        genre_stats.append({
            'genre': target_genre,
            'songs_analyzed': len(genre_lyrics),
            'positive_emotion': round(positive_emotion, 4),
            'negative_emotion': round(negative_emotion, 4),
            'emotion_ratio': round(positive_emotion / negative_emotion, 2) if negative_emotion > 0 else None,
            'status': 'Analyzed'
        })

        # Store detailed category results
        for rank, (category, score) in enumerate(top_categories, 1):
            all_results.append({
                'genre': target_genre,
                'category_type': 'top_category',
                'rank': rank,
                'category': category,
                'score': round(score, 4),
                'songs_analyzed': len(genre_lyrics)
            })

        # Also store emotion results
        all_results.append({
            'genre': target_genre,
            'category_type': 'emotion',
            'rank': 1,
            'category': 'positive_emotion',
            'score': round(positive_emotion, 4),
            'songs_analyzed': len(genre_lyrics)
        })
        all_results.append({
            'genre': target_genre,
            'category_type': 'emotion',
            'rank': 2,
            'category': 'negative_emotion',
            'score': round(negative_emotion, 4),
            'songs_analyzed': len(genre_lyrics)
        })

    # Create DataFrames
    results_df = pd.DataFrame(all_results)
    stats_df = pd.DataFrame(genre_stats)

    # Save results
    if len(results_df) > 0:
        base_name = os.path.splitext(os.path.basename(csv_file_path))[0]

        # Save detailed results
        detailed_output = f"{base_name}_genre_analysis_ALL_SONGS.csv"
        results_df.to_csv(detailed_output, index=False)
        print(f"\nDetailed results saved to: {detailed_output}")

        # Save summary statistics
        stats_output = f"{base_name}_genre_emotion_summary_ALL_SONGS.csv"
        stats_df.to_csv(stats_output, index=False)
        print(f"Emotion summary saved to: {stats_output}")

        # Show final summary
        print(f"\n📊 FINAL SUMMARY")
        print("=" * 50)

        analyzed_genres = stats_df[stats_df['status'] == 'Analyzed']
        print(f"Genres successfully analyzed: {len(analyzed_genres)}/{len(target_genres)}")

        print(f"\n🎵 EMOTION ANALYSIS BY GENRE:")
        print("=" * 35)
        for _, row in analyzed_genres.iterrows():
            print(
                f"   {row['genre'].upper():<12} | 😊 {row['positive_emotion']:.4f} | 😞 {row['negative_emotion']:.4f} | Songs: {row['songs_analyzed']}")

        # Find happiest and saddest genres
        if len(analyzed_genres) > 0:
            happiest = analyzed_genres.loc[analyzed_genres['positive_emotion'].idxmax()]
            saddest = analyzed_genres.loc[analyzed_genres['negative_emotion'].idxmax()]

            print(f"\n🏆 HAPPIEST GENRE: {happiest['genre'].upper()} (😊 {happiest['positive_emotion']:.4f})")
            print(f"🏆 SADDEST GENRE: {saddest['genre'].upper()} (😞 {saddest['negative_emotion']:.4f})")

        # Show total songs analyzed
        total_songs = analyzed_genres['songs_analyzed'].sum()
        print(f"\nTOTAL SONGS ANALYZED: {total_songs}")

        print(f"\n🎉 ANALYSIS COMPLETE!")
        print(f"Check the CSV files for detailed results!")

    else:
        print("\n❌ No results generated")


def show_genre_overview(csv_file_path):
    """
    Show overview of how many songs belong to each target genre (exclusively)
    """
    print(f"\nGENRE OVERVIEW (Exclusive Songs)")
    print("=" * 45)

    df = pd.read_csv(csv_file_path)
    genre_col = "Genre"

    target_genres = ["hip hop", "pop", "rock", "jazz", "blues", "folk", "country", "soul", "electronic", "reggae"]

    total_exclusive_songs = 0

    for target_genre in target_genres:
        def is_exclusive_genre(genre_string):
            if pd.isna(genre_string):
                return False
            genre_str = str(genre_string).lower()
            has_target = target_genre in genre_str
            other_targets = [g for g in target_genres if g != target_genre]
            has_other_targets = any(other_g in genre_str for other_g in other_targets)
            return has_target and not has_other_targets

        exclusive_songs = df[df[genre_col].apply(is_exclusive_genre)]
        count = len(exclusive_songs)
        total_exclusive_songs += count
        print(f"   {target_genre.upper():<12}: {count:>4} exclusive songs")

    print(f"   {'TOTAL':<12}: {total_exclusive_songs:>4} exclusive songs")


# USAGE
if __name__ == "__main__":
    # REPLACE THIS WITH YOUR ACTUAL CSV FILE PATH
    csv_path = "/Users/tiffany/Desktop/archive (1)/spotify_dataset.csv"  # ⬅️ CHANGE THIS

    # Show overview first
    show_genre_overview(csv_path)

    # Run the main analysis
    analyze_specific_genres_all_songs(csv_path)