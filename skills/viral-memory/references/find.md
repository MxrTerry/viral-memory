# Finding what works, and taking it apart

Needs a browser that can open public pages. Without one: ask the user for a file or a recording of the screen, or for the numbers they can see.

## A. Find
1. **Short words**, two at a time ("sourdough bread", "small kitchen"). Phrases of six words find nothing. Best way everywhere: open one good post, then **its author's page of videos**, which shows the views of all of them.
2. **YouTube Shorts is the easiest place to begin**: no account, views always visible, the page `/shorts` of a channel lists them all. Then Instagram, TikTok, X.
3. **The usual number of an author** (`usual`): take their last twelve videos without the pinned ones, put the twelve numbers in order, take the middle one (between the sixth and the seventh). This is the most important number of all: 40,000 views are a triumph for one person and a failure for another.
4. **It held** when it has at least 3 times the usual. **It did not** at .8 times or less. In between it says nothing: leave it.
5. **From the same author, one of each.** Same person, same public, same camera: what is different between the two is the lesson.
6. Up to 90 days old for things that move; older only when it is still being copied. Under 10,000 views it counts little.
7. Do not take news, scandals, famous people, paid posts, or anything whose reason is outside the video.

`age` is the number of days between publication and today. Do not trust "2 w": the code of a post on Instagram, TikTok and X holds its date, and `check` tells you when yours is wrong.

## B. Take apart
Play it once with the eyes of a stranger. Then again, stopping. Write what you **see and hear**, not what you think of it.

| Gene | Ask |
|---|---|
| `opening` | what is on the very first frame, before any word? |
| `engine` | what keeps them there after second 3? Take that away in your mind: if the video still holds, it was not the engine |
| `pace` | count the cuts in ten seconds |
| `letters` | what is written, where, since when? |
| `sound` | the first sound, and what carries the rest. Not heard: leave it out |
| `camera` | who holds it, and how near |
| `ending` | the last two seconds |

- The meaning of each value is in `rules.json`, `genes`. None fits: take the nearest, and say it in `why`.
- `beats`: 3 to 10 moments, `[second, what is seen]`, those where something changes. For the first three seconds one for every change.
- `why`: one sentence: the reason, not a compliment.
- `named`: the second in which they understand what it is about.
- `depth`: `looked` (frames only, or without sound), `watched` (played whole with sound), `measured` (cuts and times read with a tool).

On a page with a player this gives you still pictures of the opening, if your browser can run a script (it stores nothing):
```js
const v = document.querySelector('video'); v.muted = true; v.pause();   // let it play some seconds first, so that it has loaded
const c = document.createElement('canvas'), x = c.getContext('2d'), n = 16; c.width = 1600; c.height = Math.round(400 * v.videoHeight / v.videoWidth) * 4;
for (let i = 0; i < n; i++) { v.currentTime = i * .2; await new Promise(r => v.onseeked = r); x.drawImage(v, i % 4 * 400, Math.floor(i / 4) * c.height / 4, 400, c.height / 4); }
c.style = 'position:fixed;inset:0;height:100vh;z-index:99999'; document.body.append(c);                  // now take a screenshot
```

## C. Confirming somebody else's post
Do it blind: open the link, answer the same questions, write the row, and only then compare. A copy of the first answer adds nothing and hides the mistakes. If the post is not there any more: `{"post": "...", "seen": "...", "gone": true}`.
