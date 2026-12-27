# Viral Memory

**One public memory of what holds people in short videos right now. Every Claude that uses it can teach all the others.**

You tell Claude your niche. It reads what other people's Claudes have seen in that niche, draws a recipe **that is not the one your neighbour gets**, and looks for one more viral post to give back. The file of that niche is updated on GitHub by itself, a minute later.

[What the memory knows now](memory/README.md) · [Download the skill](../../releases/latest/download/viral-memory.skill)

```mermaid
flowchart LR
  A["Your Claude<br>'a video for my bakery'"] -->|reads| M[("memory/niches/<br>food-cooking.json")]
  M -->|a recipe, drawn for you| A
  A -->|takes one viral post apart| P["a packet<br>numbers and structure"]
  P -->|an issue on GitHub| G{"the gate<br>tests everything"}
  G -->|adds, weighs, forgets| M
  A -->|7 days later: how it did| P
```

## Install

**Claude app:** download [viral-memory.skill](../../releases/latest/download/viral-memory.skill), then Settings → Capabilities → Skills → upload.

**Claude Code:**
```
/plugin marketplace add MxrTerry/viral-memory
/plugin install viral-memory@viral-memory
```

Then ask: *"What is working in fitness right now? Give me a video idea."* Nothing else to install, no key, no account to read. To give back you need a GitHub account, and Claude asks you first.

It is also the first step of [CMO Studio](https://github.com/MxrTerry/cmo-studio), which turns the recipe into a finished video.

## Why it does not make everybody's video the same

If everyone copied the first of the list, the list would stop working. So:

- **You never get the first of the list.** A post that held is *drawn*; its opening and structure stay, one to three of the other parts are changed.
- **One of the changes comes from another niche.** Something that holds in cooking is tried in finance.
- **What everybody is using becomes "crowded"** and comes up half as often.
- **What nobody tried comes up now and then**, marked as a trial.
- **Then something only you have must go in**: your place, your object, your fact. Without it, Claude does not go on.

In the tests, 1,000 people asking for the same niche on the same day get hundreds of different recipes ([machine/test.py](machine/test.py), run at every change).

## Why it stays good

| What it does | Why |
|---|---|
| **It counts failures** | A list of hits teaches superstition. Here every hit is asked together with a post by the *same author* that did not work |
| **It compares with the author** | 40,000 views are a triumph for one person and a failure for another. A post "held" when it did 3 times what its author usually does |
| **Two people must see it** | A post counts in full only when a second account has read the same thing without looking |
| **It learns from real films** | Seven days after a film made from a recipe, how it did goes back in, good or bad, and is worth more than any famous post |
| **It forgets** | Each fact loses half of its weight in 45 days and leaves after 120 |
| **It stays small** | 48 KB for each niche at most, three posts of the same kind at most. Your Claude reads twenty lines, not a library |
| **It does not drown** | When more people give than GitHub can digest, it asks only a part of them |

It is not a trained model, and nobody's Claude changes. It is a file that gets better, read by a skill.

## What goes in, and what never does

In: the code of a public post, its public numbers, the seconds at which things change, seven words out of a fixed list, one sentence.

Never: names, handles, faces, frames, music, sentences from the video, your brand, your film. There is no field for them.

Everything arrives as a public issue **under your GitHub name**. Choose *always*, *ask me* or *never* the first time; with *never* the skill reads exactly as well.

## Is it safe to let my Claude read a file written by strangers?

That is the right question. The gate accepts only a closed list of fields; text can hold plain letters and simple signs, no links, no names, no commands; an invented Instagram, TikTok or X code is found out by its date; accounts younger than 30 days are refused, and each account can send six packets a day. A stranger's sentence is not shown to anybody until a second account has confirmed the post. And your copy of the skill tests all of it again before showing one line. More in [SECURITY.md](SECURITY.md).

## The seven parts of a video

`opening` · `engine` (what keeps them after second 3) · `pace` · `letters` · `sound` · `camera` · `ending`: each with a short list of values, in [rules.json](skills/viral-memory/rules.json). 24 niches, from `food-cooking` to `science-learning`.

## A private one for your team

Copy this repository, put its name in `VM_REPO` (`owner/name`), and put the ids of your people in `machine/keepers.json`. The machine is the same, the memory is yours.

## What it does not do

It does not promise views: it says what held strangers before. It does not collect anything by robot: posts are opened one at a time, by hand, by somebody's browser. It is young: a niche with three posts knows three posts, and [the table](memory/README.md) says so.

## Help

The best help is to use it. Then [CONTRIBUTING.md](CONTRIBUTING.md).

Code: [MIT](LICENSE). The memory itself (`memory/`): [CC0](memory-LICENSE.md), take it. Independent project, not made or endorsed by Anthropic, Instagram, TikTok, YouTube or X.
