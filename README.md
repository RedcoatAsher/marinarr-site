# Marinarr: coming soon

The splash page for Marinarr, a self-hosted app that follows YouTube channels, downloads new uploads with yt-dlp and files them for Jellyfin and Emby. The app itself is in development and not in this repo.

**Live page: <https://redcoatasher.github.io/marinarr-site/>**

## How the page works

- `index.html` is the whole page: no build step.
- The browser window in the hero is a mock media-server library. On each visit the page picks 14 channels at random from `channels.json`: one featured, six followed channels, five latest uploads and two in the download queue.
- Avatars and thumbnails load straight from YouTube's image servers. Nothing is copied into this repo.

## Weekly refresh

`.github/workflows/pages.yml` runs every Monday (and on demand from the Actions tab). It runs `scripts/refresh.py`, which reads each channel's avatar and latest regular video (Shorts are skipped), commits `channels.json` if anything changed, and redeploys the page. A push to `main` redeploys without refreshing.

- To change the channels, edit `scripts/channels.txt`: one handle per line, with an optional label to show under the avatar.
- A channel that fails to load keeps last week's entry. The run fails, and GitHub emails you, only if every channel fails.
- Run it locally with `python3 scripts/refresh.py channels.json`; tests with `python3 -m unittest discover -s scripts`.

## Disclaimer

Channel names, avatars and thumbnails belong to their creators and appear only to show how a library looks. None of these channels endorse Marinarr or are affiliated with it.
