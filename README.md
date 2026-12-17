# Calculator Panaginip

Run `python3 calculator.py` with Python 3 and Tkinter. Enter **4 + 4 =** to
start the song and lyrics. Press **C** or **Esc** to stop playback.
Keep the bundled MP3 next to `calculator.py`.

## Linux audio

The calculator looks for `mpg123`, `ffplay`, `mpv`, `gst-play-1.0`, `pw-play`,
or `paplay` on your PATH. You only need one player with MP3 support.

On Ubuntu or Debian, install a player with `sudo apt install mpg123`.
To check your audio output independently, run this from the project directory.

```sh
mpg123 "Panaginip - nicole (Lyrics).mp3"
```
