# Voices and sounds

## 1. Voices

Gemini through Treg speaks for everybody. They compared it with two others and chose "A for all".

1. Count the calls: one call for each speaker (up to six short lines in one call). About 0.6 to 0.9 US cents each. **Say the total, wait for the yes.** All nine films together were quoted at 7 cents and cost 4.
2. Call `mcp__Treg__call` like this, with your own text. The style says who is speaking, how old they are and what they feel. Describe it like a director, one line at a time.

```json
{"endpoint_id": "google-ai.voice-gen.gemini-3-8-flash-tts",
 "query": {"model": "gemini-3.8-flash-tts"},
 "body": {"contents": [{"parts": [
     {"text": "You stopped.", "speechMetadata": {"style": "A fragile old man of about eighty-five, gravelly, let down like a child, very quiet."}},
     {"text": "There you are.", "speechMetadata": {"style": "The same old man recognising the love of his life. Barely louder than a breath, slow, a smile through tears."}}]}],
   "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Algenib"}}}}},
 "max_cost_usd": 0.05, "idempotency_key": "stopped-oldman"}
```

3. The answer is too long for the chat and lands in a file. `$B cut_voices.py <that file> <film> stopped there` makes one file for each line in `voice/<film>/`. It prints where it cut. Giants get `--pitch .70`, tiny ones `1.4`.
4. Take another voice name for each person. If one take is wrong, record only that one again.

In the film file: `say('crawl', 1.35, 'good', 'VERY GOOD.', .20, 'near')` is shot, second in the shot, name of the recording, the words (`|` starts the second row, which is gold), height on the screen, and how it sounds: near, phone, glass, street, ear. `words=(1.2, 2.75)` gives the second each word is said when there is a long pause. `said('good')` is the mouth for this moment, for the pose that is talking.

## 2. Sounds

**One clear, real sound for each thing you see, at most three in any half second, and no dead air between.** Synthetic sounds were sent back, and so were films where a third of the time nothing could be heard. A film has 75 to 115 sounds.

- `sounds/` holds about 170 of them. Read `sounds/CREDITS.csv` first.
- New ones: CC0 recordings of FSD50K (Freesound's own collection). Each file is at `https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/<dev|eval>/<id>.wav`, titles and licences in the collection's `clips_info` files. Take only licence `publicdomain/zero`. Cut it, peak .89, save as ogg, add a line to `CREDITS.csv`.
- Freesound's search works with the person's own key. Openverse finds more. Earshot makes a sound when no recording exists.
- Not allowed, so don't try: BigSoundBank (asks AI helpers not to fetch), OpenGameArt and Kenney (block Claude).
- Check what a sound really is before using it. A file called "brakes" can be an air valve. The CLAP model (`laion/clap-htsat-unfused`) ranks a sound against a list of descriptions.

`cues()` in the film file lists them: `at('crawl', .36, 'slam_4', 'hit', -1, label='car door falls shut')`. The loudest point of the sound lands on that second. For sounds that go on (a siren, tyres, a pencil) use `anchor='start'` with `cut=` and `fade_out=`. `with_=[cue(...)]` adds a second layer to the same event. `bed(a, b, 'town', -50)` is what a place sounds like when nothing happens. `ROOMS = {'Road': 'street', 'Cabin': 'car'}` gives each place its echo (the list is in `voice.ROOMS`).

Then, before `test_films.py`: `$B soundtrack.py episodes/<film>.py`. The mixer is in `engine/real_sfx/`. The result is kept in `sfx/`.

Something audible belongs in the first half second. `tests/test_films.py` checks that, the three-in-half-a-second rule, the credits, and that nobody talks over somebody else.

## 3. Music

Every film from number 4 on has music inside. The pieces are in `engine/music/`, all public domain (CC0), most of them by Komiku, who writes for games. `music/CREDITS.csv` says where each comes from. In the film file:

```python
def music():
    from music import tune
    s = lambda shot, t: AT[shot] + t
    return [tune(0, s('mirror', .02), 'chase', 1, end='stop'), tune(s('mirror', 1.95), s('signal', 3.95), 'sneak', -2, fade=(.3, .5))]
```

- `end='stop'`: somebody pulls the plug, half a second of slowing down. For the moment everybody looks at you. `end='cut'`: dead, only the room rings. For a door, a blow, a scare. `end='fade'`: the story goes on.
- `how='speaker'`: out of a box in the ceiling (the plane). `how='far'`: behind a wall, or a memory. `backwards=True`: when the story runs backwards.
- Two to seven pieces a film, one feeling each. Neighbouring films don't share their main piece.
- The music is at -25 dB, voices at -19, and it steps back 13 dB for every word by itself (the rooms and streets do, too). At 7.5 dB two quiet lines of film 11 could no longer be understood.
- New pieces: archive.org, albums by Komiku, Monplaisir or Loyalty Freak Music with licence `publicdomain/zero`. Cut 14 to 34 seconds, start on a beat, peak .8, 48000 Hz, one line in `CREDITS.csv`.
- `$B soundtrack.py episodes/<film>.py`, then `$B tests/test_films.py`: it checks dead air and that every word stands 8 dB above the music. If the pictures exist already, `$B finish.py episodes/<film>.py <pictures> out.mp4` writes the film again in 2 minutes.
