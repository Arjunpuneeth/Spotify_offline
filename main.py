#!/usr/bin/env python3
"""
Spotify to YouTube Music Downloader
Downloads all songs from a Spotify playlist and saves them as MP3 files.
"""

import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import yt_dlp
from mutagen.easyid3 import EasyID3
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SpotifyDownloader:
    def __init__(self):
        load_dotenv()
        self.client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.playlist_url = os.getenv('SPOTIFY_PLAYLIST_URL')
        self.output_dir = os.getenv('OUTPUT_DIRECTORY', './downloads')

        self._validate_config()
        self._init_spotify()
        self._init_output_dir()

    def _validate_config(self):
        """Validate all required configuration is present."""
        missing = []
        if not self.client_id:
            missing.append('SPOTIFY_CLIENT_ID')
        if not self.client_secret:
            missing.append('SPOTIFY_CLIENT_SECRET')
        if not self.playlist_url:
            missing.append('SPOTIFY_PLAYLIST_URL')

        if missing:
            logger.error(f"Missing configuration: {', '.join(missing)}")
            logger.error("Please create a .env file with required variables. Use .env.example as template.")
            sys.exit(1)

    def _init_spotify(self):
        """Initialize Spotify client."""
        try:
            auth_manager = SpotifyClientCredentials(
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            self.sp = spotipy.Spotify(auth_manager=auth_manager)
            logger.info("✓ Spotify client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Spotify client: {e}")
            sys.exit(1)

    def _init_output_dir(self):
        """Create output directory if it doesn't exist."""
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Output directory ready: {self.output_dir}")

    def _extract_playlist_id(self, url):
        """Extract playlist ID from Spotify URL."""
        try:
            if '/playlist/' in url:
                return url.split('/playlist/')[1].split('?')[0]
            else:
                logger.error("Invalid Spotify playlist URL format")
                sys.exit(1)
        except Exception as e:
            logger.error(f"Failed to extract playlist ID: {e}")
            sys.exit(1)

    def get_playlist_songs(self):
        """Fetch all songs from the Spotify playlist."""
        try:
            playlist_id = self._extract_playlist_id(self.playlist_url)
            logger.info(f"Fetching playlist: {playlist_id}")

            songs = []
            offset = 0
            limit = 50

            while True:
                results = self.sp.playlist_tracks(playlist_id, offset=offset, limit=limit)
                items = results.get('items', [])

                if not items:
                    break

                for item in items:
                    track = item['track']
                    if track:
                        song = {
                            'title': track['name'],
                            'artist': track['artists'][0]['name'] if track['artists'] else 'Unknown',
                            'album': track['album']['name'] if track['album'] else 'Unknown',
                        }
                        songs.append(song)

                offset += limit

            logger.info(f"✓ Found {len(songs)} songs in playlist")
            return songs
        except Exception as e:
            logger.error(f"Failed to fetch playlist songs: {e}")
            sys.exit(1)

    def _sanitize_filename(self, filename):
        """Remove invalid characters from filename."""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '')
        return filename.strip()

    def _search_youtube(self, query):
        """Search YouTube for a song and return the best match."""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'default_search': 'ytsearch1',
                'format': 'bestaudio/best',
                'extract_audio': True,
                'audio_format': 'mp3',
                'audio_quality': '192',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'skip_unavailable_fragments': True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(query, download=False)
                if info and 'entries' in info:
                    return info['entries'][0]['webpage_url']
        except Exception as e:
            logger.warning(f"YouTube search failed for '{query}': {e}")

        return None

    def _download_audio(self, url, output_path):
        """Download audio from YouTube URL."""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': output_path,
                'skip_unavailable_fragments': True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                return True
        except Exception as e:
            logger.warning(f"Download failed for {url}: {e}")
            return False

    def _add_metadata(self, file_path, title, artist, album):
        """Add ID3 metadata to MP3 file."""
        try:
            audio = EasyID3(file_path)
            audio['title'] = title
            audio['artist'] = artist
            audio['album'] = album
            audio.save()
        except Exception as e:
            logger.warning(f"Failed to add metadata to {file_path}: {e}")

    def download_songs(self):
        """Download all songs from the playlist."""
        songs = self.get_playlist_songs()

        if not songs:
            logger.warning("No songs found in playlist")
            return

        logger.info(f"\nStarting download of {len(songs)} songs...\n")

        successful = 0
        failed = 0

        for idx, song in enumerate(songs, 1):
            title = song['title']
            artist = song['artist']
            album = song['album']

            # Create artist folder
            artist_folder = Path(self.output_dir) / self._sanitize_filename(artist)
            artist_folder.mkdir(parents=True, exist_ok=True)

            # Create file path
            filename = self._sanitize_filename(f"{title}.mp3")
            file_path = artist_folder / filename

            # Skip if already downloaded
            if file_path.exists():
                logger.info(f"[{idx}/{len(songs)}] ⊘ {artist} - {title} (already exists)")
                continue

            logger.info(f"[{idx}/{len(songs)}] ⏳ Searching: {artist} - {title}")

            # Search and download
            search_query = f"{artist} {title}"
            youtube_url = self._search_youtube(search_query)

            if not youtube_url:
                logger.warning(f"[{idx}/{len(songs)}] ✗ {artist} - {title} (not found on YouTube)")
                failed += 1
                continue

            if self._download_audio(youtube_url, str(file_path.with_suffix(''))):
                self._add_metadata(file_path, title, artist, album)
                logger.info(f"[{idx}/{len(songs)}] ✓ {artist} - {title}")
                successful += 1
            else:
                logger.warning(f"[{idx}/{len(songs)}] ✗ {artist} - {title} (download failed)")
                failed += 1

        logger.info(f"\n{'='*50}")
        logger.info(f"Download complete!")
        logger.info(f"✓ Successful: {successful}")
        logger.info(f"✗ Failed: {failed}")
        logger.info(f"Total: {len(songs)}")
        logger.info(f"Location: {self.output_dir}")
        logger.info(f"{'='*50}")


def main():
    try:
        downloader = SpotifyDownloader()
        downloader.download_songs()
    except KeyboardInterrupt:
        logger.info("\nDownload cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
