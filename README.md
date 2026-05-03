# Spotify to YouTube Music Downloader

A Python tool that downloads all songs from a Spotify playlist and saves them as MP3 files organized by artist.

## Features

- ✅ Download entire Spotify playlists automatically
- ✅ Organize songs by artist in folders
- ✅ Add ID3 metadata (title, artist, album) to MP3 files
- ✅ Skip already downloaded songs
- ✅ Progress tracking and detailed logging
- ✅ Safe handling with environment variables (no hardcoded secrets)

## Prerequisites

- Python 3.7+
- FFmpeg (required for audio conversion)
  - **Windows**: Download from https://ffmpeg.org/download.html or use `choco install ffmpeg`
  - **Mac**: `brew install ffmpeg`
  - **Linux**: `sudo apt-get install ffmpeg`

## Setup

### 1. Get Spotify API Credentials

1. Go to https://developer.spotify.com/dashboard
2. Log in or create a Spotify developer account (free)
3. Create a new app
4. Copy your **Client ID** and **Client Secret**

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in:
   ```
   SPOTIFY_CLIENT_ID=your_client_id_here
   SPOTIFY_CLIENT_SECRET=your_client_secret_here
   SPOTIFY_PLAYLIST_URL=https://open.spotify.com/playlist/xxxxx
   OUTPUT_DIRECTORY=./downloads
   ```

   **Where to find your playlist URL:**
   - Open your playlist on Spotify
   - Click the three dots menu → "Share" → "Copy link to playlist"
   - Paste into `SPOTIFY_PLAYLIST_URL`

### 4. Run the Downloader

```bash
python main.py
```

## Output Structure

Downloaded songs will be organized like this:

```
downloads/
├── Artist Name 1/
│   ├── Song 1.mp3
│   ├── Song 2.mp3
│   └── Song 3.mp3
├── Artist Name 2/
│   └── Song 4.mp3
└── ...
```

## Configuration Options

Edit `.env` to customize:

| Variable | Description | Example |
|----------|-------------|---------|
| `SPOTIFY_CLIENT_ID` | Your Spotify API Client ID | `abc123xyz` |
| `SPOTIFY_CLIENT_SECRET` | Your Spotify API Secret | `secret123` |
| `SPOTIFY_PLAYLIST_URL` | Full URL to your playlist | `https://open.spotify.com/playlist/xxx` |
| `OUTPUT_DIRECTORY` | Where to save downloaded songs | `./downloads` or `C:\Music` |

## Troubleshooting

### "FFmpeg not found"
- Install FFmpeg and add it to your system PATH
- Verify: `ffmpeg -version` in terminal

### "Invalid Spotify credentials"
- Check Client ID and Secret are correct
- Regenerate credentials from https://developer.spotify.com/dashboard

### "Playlist not found"
- Verify playlist URL is correct format
- Make sure the playlist is public or you have access

### Download stuck on a song
- The tool will skip it and move to the next song
- Run again later to retry

## Notes

- Downloaded songs come from YouTube, so quality depends on source availability
- Only download songs you have rights to download
- The tool respects existing downloads and won't re-download
- All credentials are stored in `.env` which is git-ignored for security

## License

MIT
