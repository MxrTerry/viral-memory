# Finding what works, and taking it apart

Needs a browser that can open public pages. Without one: ask the user for a file or a recording of the screen, or for the numbers they can see.

## A. Find
1. **Short words**, two at a time ("sourdough bread", "small kitchen"). Phrases of six words find nothing. Best way everywhere: open one good post, then **its author's page of videos**, which shows the views of all of them.
2. **YouTube Shorts is the easiest place to begin**: no account, views always visible, the page `/shorts` of a channel lists them all. Then Instagram, TikTok, X.
3. **The usual number of an author** (`usual`), before anything else: it tells you what is worth taking apart. On their page of videos (on Instagram `/<author>/reels/`: the views are under each one, even when the post itself shows only likes) skip the pinned ones, take the next twelve in the order of the page, put the numbers in order, take the middle (between the sixth and the seventh). 40,000 views are a triumph for one person and a failure for another. Without this number a post teaches nothing. Take `views` whenever that page shows them.
4. **It held** at 3 times the usual or more, with 10,000 views at least. **It did not** at .8 times or less, when the author usually has 2,000 or more and the post is at least 7 days old: a young one may still grow. Everything else says nothing: leave it, and do not take it apart. `check` tells you.
5. **From the same author, one of each.** Same person, same public, same camera: what is different between the two is the lesson. In a niche, four authors at least: two people are not a niche.
6. Up to 90 days old for things that move; older only when it is still being copied.
7. No news, scandals, famous people, paid posts, or anything whose reason is outside the video. If the second half sells a named product without saying that it is paid, say so in `why`.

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
| `ending` | the last two seconds, looked at twice |

- The meaning of each value is in `rules.json`, `genes`. None fits: take the nearest, and say it in `why`.
- **`proof`**: does the first picture already show what the words claim? `true` or `false`. Two videos can share all seven genes, and this alone separates the one that held from the one that did not.
- `beats`: 3 to 10 moments, `[second, what is seen]`, those where something changes. For the first three seconds one for every change. Only for posts that held.
- `why`: one sentence: the reason, not a compliment. For a post that did not hold: what is missing.
- `named`: the second in which they understand what it is about.
- `depth`: `looked` (frames only, or without sound, even if the cuts were measured), `watched` (played whole with sound), `measured` (with sound, and cuts and times read with a tool).

On a page with a player this gives you still pictures, if your browser can run a script. It stores nothing. Let the video play some seconds first, so that it has loaded. A frame that did not arrive in 5 seconds has a red label: do not trust it.
```js
const v = document.querySelector('video'), wait = ms => new Promise(r => setTimeout(r, ms)); v.muted = true; v.pause();
window.sheet = async times => {
  const c = document.createElement('canvas'), x = c.getContext('2d'), w = 240, h = Math.round(w * v.videoHeight / v.videoWidth);
  c.width = w * 8; c.height = h * Math.ceil(times.length / 8); x.font = '20px sans-serif';
  for (const [i, t] of times.entries()) {
    const came = new Promise(r => v.addEventListener('seeked', () => r(true), { once: true })); v.currentTime = t;
    const ok = await Promise.race([came, wait(5000)]); await wait(120);
    const X = i % 8 * w, Y = Math.floor(i / 8) * h; x.drawImage(v, X, Y, w, h); x.fillStyle = ok ? '#000' : '#f00'; x.fillRect(X, Y, 74, 26); x.fillStyle = '#fff'; x.fillText(t.toFixed(1), X + 6, Y + 20);
  }
  document.querySelectorAll('.vm').forEach(e => e.remove()); c.className = 'vm'; c.style = 'position:fixed;inset:0;max-width:100vw;max-height:100vh;z-index:99999'; document.body.append(c);
};
sheet([...Array(16)].map((_, i) => i * .2));                                                         // the opening: take a screenshot
// then: sheet([...Array(12)].map((_, i) => i * (v.duration - 2) / 12).concat([2, 1.4, .8, .2].map(s => v.duration - s)))   the whole, and the end
```

## C. Confirming somebody else's post
Do it blind: open the link, answer the same questions, write the row, and only then compare. A copy of the first answer adds nothing and hides the mistakes. If the post is not there any more: `{"post": "...", "seen": "...", "gone": true}`.
