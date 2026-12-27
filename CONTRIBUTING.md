# Helping

**With Claude:** install the skill and use it. After a recipe it asks you for one small job: a post to add, or one to confirm.

**Without Claude:** open an issue called `memory: <niche>` (for example `memory: food-cooking`) whose text is a packet like the one in [packet.md](skills/viral-memory/references/packet.md). How to read a post: [find.md](skills/viral-memory/references/find.md). The machine answers within a minute or two.

What helps most, in this order:
1. **How your own film did** seven days after a recipe, above all if it did badly.
2. **Confirming** a post that one person only has seen.
3. **A pair**: one post that held and one that did not, by the same author.
4. A niche that is still empty.

**Changes to the code:** a pull request. The tests run by themselves on Linux and Windows (`python machine/test.py`). `vm.py` and `vm.ps1` must keep saying the same thing. A new niche or a new value of a part is a pull request on `rules.json`: say what it means and show two posts that need it.

**A post that should not be here** (yours, or somebody's who is under 18): an issue called `remove: <code>`. No reason needed.

**The keepers** (`machine/keepers.json`) can put packets in `inbox/` instead of opening an issue. The test is the same, the answer is in the log of the run.
