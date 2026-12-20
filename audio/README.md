# Audio

Recorded readings of some chapters of the earlier edition. They are off the site and stay here until Stan decides
(decisions a28 and a50); `narration.js` at the top of the repository is the player.

- **Files:** `<number>-<Book>/<book>-<chapter>-samuel.mp3`, with a `.json` beside each one giving each line's words, verse
  and start and end times.
- **Before they can be used again:** the player finds a line by its number, and the lines have changed since the
  recordings were made. It should match by the words, which the timing files store. No new recording is needed for that.
- **Making more:** `python audio/generate_audio.py --book jacob --dry-run` counts the characters without spending credits;
  without `--dry-run` it records. It needs `ELEVENLABS_API_KEY` in the environment, never in a file here. It reads the
  earlier front page's `books/`, so it must be pointed at the 1830 text (`0-data/1830/reader/text/`) first.
- **Voice:** ElevenLabs "Samuel" (`ddDFRErfhdc2asyySOG5`, `eleven_multilingual_v2`). Another voice on that model put in
  sounds that are not English. Test one chapter before a batch.
