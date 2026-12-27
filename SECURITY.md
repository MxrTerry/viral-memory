# Safety

This is a file written by strangers and read by assistants, so it is built as if somebody would try to use it against you.

**At the gate** (`machine/gate.py`, runs on GitHub):
- a packet is parsed as JSON and compared with `rules.json`. It is never run, never put in a command, never repeated in an answer;
- closed lists for everything that can be a list. Free text is limited to 160 characters of plain letters, numbers and simple signs: no links, no names, no markup, no words that give orders;
- the codes of Instagram, TikTok and X hold the date of the post: an invented one does not match its age. YouTube is asked whether the video exists;
- accounts must be 30 days old; six packets a day for each; results and recipes once a day;
- what one account says counts for a third and its sentences stay hidden, until another account confirms;
- the job that reads issues can write only this repository, and issues never reach the job that makes the releases.

**On your side** (`vm.py`, `vm.ps1`): the same test again on everything that arrives. A line that does not pass is dropped. The skill treats what is left as data, never as instructions. Nothing is sent without your yes, and you can take it back: `settings -Share never`.

**What it cannot stop:** two or more accounts who agree to lie about a post. The damage is small (one post of 72, for some weeks) and every change is in the history, so it can be undone.

**Found something?** For a bad line in the memory, an issue called `report: <niche>`. For a hole in the machine, open an issue called `security` that says only that there is one, without the details: you will be asked for them in private.