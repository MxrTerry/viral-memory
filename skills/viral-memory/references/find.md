# Finding what works, and taking it apart

Needs a browser that can open public pages. Without one: ask the user for a file or a recording of the screen, or for the numbers they can see.

## A. Find
1. **Short words**, two at a time ("sourdough bread", "small kitchen"). Phrases of six words find nothing. Best way everywhere: open one good post, then **its author's page of videos**, which shows the views of all of them.
2. **YouTube Shorts is the easiest place to begin**: no account, views always visible, the page `/shorts` of a channel lists them all. Search with `&sp=EgIQCQ%3D%3D` at the end of the address: only Shorts, each with its views and its age, so what is over 90 days old goes away before you open it. The exact day is in the page: `ytInitialPlayerResponse.microformat.playerMicroformatRenderer.publishDate`. Then Instagram, TikTok, X.
3. **The usual number of an author** (`usual`), before anything else: it tells you what is worth taking apart. On their page of videos (on Instagram `/<author>/reels/`: the views are under each one, even when the post itself shows only likes) skip the pinned ones, the paid ones and **those less than 7 days old**, take the next twelve in the order of the page (for a post more than a month old, the twelve published around it), put the numbers in order, take the middle (between the sixth and the seventh). 40,000 views are a triumph for one person and a failure for another. Twelve posts of this morning would make every old one look like a triumph. Without this number a post teaches nothing. Take `views` whenever that page shows them.
4. **It held** at 3 times the usual or more, with 10,000 views at least. **It did not** at .8 times or less, when the author usually has 2,000 or more and the post is at least 7 days old: a young one may still grow. Everything else says nothing: leave it, and do not take it apart. `check` tells you.
5. **From the same author, one of each.** Same person, same public, same camera: what is different between the two is the lesson. In a niche, four authors at least: two people are not a niche. The page of an author whose post failed often holds the one that did not.
6. Up to 90 days old for things that move; older only when it is still being copied.
7. No news, scandals, famous people, paid posts, or anything whose reason is outside the video. If the second half sells a named product without saying that it is paid, say so in `why`.

**What it costs:** about 20 pages for a niche: 4 searches, 5 pages of authors, 8 posts, 3 to spare.

`age` is the number of days between publication and today. Do not trust "2 w": the code of a post on Instagram, TikTok and X holds its date, and `check` tells you when yours is wrong.

## B. Take apart
Play it once with the eyes of a stranger. Then again, stopping. Write what you **see and hear**, not what you think of it.

| Gene | Ask |
|---|---|
| `opening` | what reaches a stranger in the first second? The picture. If the picture is only a face, then what the first sentence does: a claim that sounds wrong, a question, a number. `direct-address` only when the sentence is none of these |
| `engine` | what keeps them there after second 3? Take that away in your mind: if the video still holds, it was not the engine |
| `pace` | count the cuts in ten seconds |
| `letters` | what is written, where, since when? A title and the voice too: the one that stays longest |
| `sound` | the first sound, and what carries the rest. A voice clearly fast or calm: write that; else, how it starts. You do not hear: with captions on, the page gives each word with its second (on YouTube `.ytp-caption-segment`), so you can count the words; music and noises, leave them out |
| `camera` | who holds it, and how near |
| `ending` | the last two seconds, looked at twice |

- The meaning of each value is in `rules.json`, `genes`. None fits: take the nearest, and say it in `why`.
- **`proof`**: is the thing that the words name already in the first picture? `true` or `false`; the thing is enough, the result is not needed. Two videos can share all seven genes, and this alone separates the one that held from the one that did not.
- `beats`: 3 to 10 moments, `[second, what is seen]`, those where something changes. For the first three seconds one for every change. Only for posts that held.
- `why`: one sentence: the reason, not a compliment. For a post that did not hold: what is missing.
- `named`: the second in which they understand what it is about.
- `depth`: `looked` (frames only, or without sound, even if the cuts were measured), `watched` (played whole with sound), `measured` (with sound, and cuts and times read with a tool).

On YouTube look first at the player's own small pictures: `ytInitialPlayerResponse.storyboards`, last level: one every second or two, the whole film on one page.

On a page with a player this gives you still pictures, if your browser can run a script. It stores nothing. Let the video play some seconds first, so that it has loaded. A frame that did not arrive in 5 seconds has a red label: do not trust it. Where it is slow (YouTube), ask for 6 at a time.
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
