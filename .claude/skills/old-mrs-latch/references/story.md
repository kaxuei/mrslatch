# Ideas, script, facts and post text

## Contents

1. Ideas
2. The script
3. Facts
4. Post text

## 1. Ideas

`craft.md` part 2 says how to find them, `viral.md` part 2 what kind to look for. Make at least 12, throw away the first 5, and check the rest against the stories already used (the table in `HANDOFF.md`, the files in `post/`, and `results.py report`). Run the scout on what is left. Drop an idea if you can't draw its object **and** its shadow, or if the proof is thin.

For the batch, choose 7: about 4 deadly objects and 3 folklore rules, from 7 different countries or decades. One may be a clever secret like the first episodes, so the results log can compare.

**Red** is a true story. It has a keyhole and one brass key for each person who knows, and the number of keys is the true count. If nobody can count who knew, use no keys and say so. **Blue** is a monster. It has no keys, and its last line is the broken rule.

## 2. The script

One file for each story in `ideas/`. `script_check.py` reads exactly this form:

```
# The colander

- Kind: rule                        (rule, object or secret)
- At risk: whoever sleeps in the house. You, tonight
- Twist: 2                          (the number of the line where the lie falls)
- Rule: it has to count every hole
- Someone will argue: did people in Greece ever believe this, or only tell it?
- Who sends it: Greeks to their cousins
- The default here is: "five creepy Christmas monsters". Ours is one bowl and one number
- Topic: OPEN, best 670,000 views, crowded this week: no
- Proof: https://... https://...
- We made up: the last line
- Close-up: the finger over the third hole
- Object that changes: the candle burns down

| | She says | We see |
| --- | --- | --- |
| 1 | Put this outside your door tonight. | A colander on the table. Its shadow throws dots of light on the wall. |
| 2 | It keeps a goblin busy until morning. | The lamp swings. One dot blinks. |
```

- 130 to 160 words in 16 to 20 lines make 60 to 70 seconds with short pauses. No line over 14 words. Short plain sentences. She states facts. No "imagine", no "did you know". She says the twist once and stops.
- "We see" names the real object, the shadow, and what changes. If two lines in a row show the same thing, one of them is missing a surprise.
- Plan 5 or 6 tables, 8 to 10 swings, one or two close-ups, and the viewer's own shadow at the end.
- Say what went into every number and name. A machine can count words. It can't tell whether the story is true or worth telling.
- Voice cost: 0.6 to 0.9 US cents a call, 3 or 4 calls. The last three stories came to 1.7 to 2.4 cents each, so a batch of 5 is about 12 cents. Say the total for the whole batch.

Nothing is recorded until they say yes to the words and the cost.

## 3. Facts

- Open two sources for every fact in a true story. A search result is not an opened page.
- Go back to the oldest source you can reach. Many pages copy one another, so ten of them can be one source.
- If a good story has no proof from its own time, she says "they say", and the pinned comment says why.
- Say clearly which pictures are only ours, such as snow on the guests' hats.
- Real victims get a name if the sources give one, and no jokes. Show what was done to them by the object, never the injury.
- Folklore belongs to people who are alive and will read the comments. Get the name and the country right, write how to say it for her, and don't mix two traditions.
- Check the post text for new facts too. One got into a caption without a source, and had to come out.

## 4. Post text

`new_episode.py` makes `post/epN_post.md` with the right headings.

- **YouTube title:** one plain fact, usually the first line made complete. Under 60 letters.
- **Caption:** one or two short sentences with a person, a place or a number in it. No question. Then "The proof is in the pinned comment." Four plain tags: the topic, two for the kind, and #animation.
- **Pinned comment:** what is true, what is legend, what is disputed, what we made up. The last line is the honest question from the script. A short version for TikTok, which cuts long ones.
- **Cover:** the moment with the truth on the wall and readable words. Frame 0 is thin and moving, so never use it.
- Never ask for likes, shares or follows.
- Clean it with `craft.md` part 4.
- Remind them: the slot from the posting test, scheduled ahead, AI label on.
