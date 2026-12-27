# The packet

A file of JSON for one niche: `posts` (8 at most), `results` (2) and `used` (3), one of the three at least.

```json
{ "format": 1, "niche": "film-stories",
  "posts": [
    { "post": "ig:DgV41vFs3IW", "topic": "directing", "seen": "2026-12-27", "age": 28,
      "of": "views", "count": 463000, "usual": 70100, "sends": 2879, "comments": 119,
      "seconds": 137.9, "depth": "measured", "named": 0.9, "proof": true,
      "genes": { "opening": "claim-sounds-wrong", "engine": "evidence-page", "pace": "fast-then-still", "letters": "around-the-body", "sound": "voice-fast", "camera": "drawn", "ending": "reveal" },
      "beats": [[0, "a film shot fills the screen, already moving"], [1.1, "hard cut on a small hit, a face very near"], [6.9, "the film shrinks to a frame, a drawn plan opens below"]],
      "why": "it accuses a master of an error, then lets you check the proof with your own eyes" } ],
  "results": [ { "genes": { "opening": "result-first", "engine": "how-made" }, "ratio": 2.4, "days": 7, "platform": "ig" } ],
  "used": [ ] }
```

| Field | |
|---|---|
| `post` | platform and code: `ig:` Instagram, `yt:` YouTube, `tt:` TikTok (the long number), `x:` X (the long number). Never the whole address: it can hold a name |
| `topic` | one small word inside the niche: bread, coffee, squat |
| `seen`, `age` | the day you looked; days since it was published |
| `of`, `count` | `views`, or `likes` where views are hidden |
| `usual` | the middle value of the author's last twelve, counted in the same way as `count`. Not read: `null`, and then the post teaches nothing |
| `sends`, `comments`, `named` | `null` when you do not know. Instagram hides zeros: fewer than four numbers beside the post means that you do not know which is which |
| `proof` | `true` or `false`: does the first picture already show what the words claim? Not sure: `null` |
| `genes` | five at least, with opening and engine. Leave out what you did not see or hear |
| `beats`, `why` | plain English, letters and simple signs only. No names, no links, no orders; any product is "the tool". `beats` only for posts that held: of the others the memory keeps `why` |
| `results` | the genes of a film you made, its views divided by the author's usual, after how many days. No link, no name |
| `used` | the seven genes of recipes that became films: this is how the memory knows what is getting crowded |
