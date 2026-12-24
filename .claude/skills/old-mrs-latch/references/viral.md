# What gets watched, and how to use it

## Contents

1. What was measured
2. Two story engines
3. The first six and a half seconds
4. The end
5. Comments and sends
6. Check a topic
7. Read our own numbers
8. The posting test
9. The apps' rules
10. What nobody knows

## 1. What was measured

On December 24, 2026, 804 TikToks and Reels were read through treg: numbers, captions, a few transcripts and comments. 360 of them were story TikToks since October. Nobody watched the videos themselves.

| Middle values | Over 1 million views (30 videos, 12 accounts) |
| --- | --- |
| Likes per view | 10.6% |
| Shares per view | 0.8% |
| Saves per view | 1.1% |
| Length | 76 seconds. Half of them ran 60 to 75 |

| What stood out | Numbers | What we do |
| --- | --- | --- |
| Ordinary object, terrible truth | Glowing paint that was radium: 12.6 million. A cartoon that sent children to the hospital: 2.0 million, from an account with 24,000 followers | Our red stories |
| A folklore rule that turns your instinct around | "If he sounds far away, he is behind you": 25.2 million. A monster that can only count to 12: 4.5 million | Our blue stories |
| Object and shadow as pure spectacle | Shadow drawings around everyday objects: 100 million and more on Instagram | The look is right. Don't change it |
| 60 to 75 seconds | Middle 23,000 views, against 360 for videos under 45 seconds | Keep 60 to 70 |
| A question in the caption | Middle 620 views, against 5,700 without | Captions state a fact |
| Posting time | 30 of 55 TikToks over 500,000 views went up from 21:00 to 24:00 or 15:00 to 18:00 UTC. Of all of them, a third did | See the posting test |

These are links between numbers, not causes. Big accounts post at those times, and search shows hits first.

## 2. Two story engines

**Red: the deadly everyday object.** True. The viewer owns one, or their grandmother did.

1. The object as people loved it. (the lie)
2. What it was doing to them. (the truth, by second 6.5)
3. One person or group, by name or trade. What they were told.
4. The small habit that made it worse. The detail people repeat to a friend.
5. Somebody knew. Who, and since when. (keys, if you can count them)
6. What changed because of them.
7. The object today, still on the table.

**Blue: one country, one monster, one rule.** Folklore.

1. The rule, as an order or a fact you can test tonight.
2. Why it works against your instinct. (by second 6.5)
3. What it does, in parts. Never the whole monster.
4. "You", or somebody at a door. Not "a man once".
5. The rule nearly fails.
6. It holds.
7. The rule comes back broken. A real object on the table is missing, moved, or one too many.

Name the country in line 2 or 3. People from there come to correct us, and that is a good comment section if we were careful. No stories from the Philippines on this account, because the person asked for that.

Leads that nobody has checked yet. Run the scout, then open two sources: green wallpaper with arsenic, the shoe shop x-ray machine, exploding billiard balls, the baby bottle that could not be cleaned, burning crinoline dresses, hat makers and mercury; the Icelandic Yule Cat, shoes turned around against the Mare, the Domovoi who moves house in an old boot, vampires who have to count seeds, Black Shuck, the Nøkken.

Used or crowded in December 2026: radium and other glowing poisons (eight hits in two weeks), El Silbón, the Rougarou, the Kunekune, phossy jaw, the dancing plague.

## 3. The first six and a half seconds

| Second | Heard | Seen |
| --- | --- | --- |
| 0.0 | the latch | the lamp is already swinging, a shadow opens out of the object |
| 0.3 | line 1, the lie, 9 words or fewer | the words appear on the shadow. The object is something you know |
| about 3 | the lamp | the shadow turns into the truth |
| to 6.5 | line 2, the truth. Somebody is in danger | the truth fills half the wall |

- Read line 1 to somebody who has not seen the object. If they ask "so what?", the danger is missing.
- With the sound off, the first two pictures must still tell the lie and the truth.
- Write six first lines and throw away the first three. Show the winner and one other.

## 4. The end

The last line uses a word from the first three lines or from the rule, and makes it mean something else. The hit about the whistle ends with "He sounds so far away", and only people who listened know why that is bad. They watch again.

A concrete picture, never a lesson. "The paint is still glowing", not "Some secrets never fade".

Don't reuse "Now you do" or "Now you know too". No "Part 2".

## 5. Comments and sends

- Instagram's head names sends, next to watch time and likes, as what carries a Reel to strangers. So every script names **who would send this to whom**: nurses, Greeks, people with old wallpaper.
- Every script has **"Someone will argue"**: an honest question with two sides that the sources left open. It ends the pinned comment.
- Never ask for likes, shares or follows, and never plant a mistake to get corrected.
- For the first hour the person answers comments, short and in her dry voice if they like. Someone from the country who corrects a detail gets thanked, and the correction goes into the pinned comment.

## 6. Check a topic

Free, through the treg connector, up to 200 searches a day for each app. Two or three searches for one topic are enough. Save each answer to a file (`_save_result_to_file`), because one answer can be 4 MB.

```json
{"endpoint_id": "treg.tiktok.search.videos:free", "params": {"q": "arsenic green wallpaper", "limit": 30}, "headers": {"X-Treg-Route-Prefer": "tikhub,anyapi"}}
{"endpoint_id": "treg.instagram.search.reels:free", "params": {"q": "arsenic wallpaper history"}}
```

Then `python3 S/scout.py --must arsenic,wallpaper answer1.txt answer2.txt`. It says STRONG, OPEN, CROWDED or THIN and shows the best captions. Use the captions to find an angle nobody took. Never copy a script, a picture or a character.

## 7. Read our own numbers

Also free. On the morning you plan a batch:

```json
{"endpoint_id": "treg.tiktok.user.videos:free", "params": {"sec_uid": "MS4wLjABAAAAgBn2V7jt9A-ka_rBUYrgRQE6W1_atROr6TPjmAsN47bG_Zc3Tbw7fUDxgqD8OLQl"}}
{"endpoint_id": "treg.instagram.user.reels:free", "params": {"username": "oldmrslatch"}, "headers": {"X-Treg-Route-Prefer": "anyapi,scrapecreators"}}
```

`python3 S/results.py add answer.txt ...`, then `results.py tag tiktok:ID ep=7 kind=rule opening=moving` for each new video, then `results.py report`. It gives no advice before 10 videos are two days old, and neither do you.

The apps' own pages know more than treg does. Ask the person for two numbers from them: average watch time, and the share of viewers still there after 3 seconds. Compare our own videos with each other: the one that keeps the most people at 3 seconds has the opening to copy. If many leave in the middle, look at the line where they leave.

First numbers, December 24, 2026, one to two days after posting: Jane Eyre 136 on TikTok and 138 on Instagram, the fairies 168 and 430.

## 8. The posting test

Six posts at each time, turning: 8 PM, 11 PM, 7 AM Manila, then again. Never two at the same time in a row, and never one kind of story always at one time, or you can't tell which of the two did it. The person schedules them ahead in the apps. `results.py report` compares them when each time has three videos that are two days old. Stop the test after 18.

One film a day at most. Quality first.

## 9. The apps' rules

Look these up again before you repeat them. They change. Read on December 24, 2026: techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos, lilachbullock.com/tiktok-creator-rewards-philippines, socialpilot.co/blog/instagram-reels-algorithm.

- **AI label on, always.** The apps ask for it.
- **YouTube** (July 2026) does not pay for generic, repetitive, template-like videos, with or without AI. What protects us: new tables and new people for each story, sources, a pinned comment that says what is ours.
- **TikTok's rewards** need videos over a minute, an adult's account, and a country on its list. In November 2026 the Philippines was still reported as missing. So don't stretch a video for that money.
- **No watermark** from one app in a video for another. Send the clean file.

## 10. What nobody knows

Whether the look, the voice or the story decides for this account. Whether 11 PM beats 8 PM. Whether an old woman's slow voice keeps people or loses them. That is what the results log is for. Change one thing at a time, and write down which.
