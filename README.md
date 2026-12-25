# LLM from scratch

Code for the "LLM from scratch" article series. We build a tiny language model from the bottom up, one stage at a time, using characters as tokens in the early lessons.

You need Python 3.8 or newer. No other packages.

## Layout

One folder for each article, numbered in reading order and named after the article.

| Folder | Script | What it does |
|---|---|---|
| `01-introduction` | `stage0_counting.py` | Counts which letter follows which, then writes text from the counts |
| `02-turn-text-into-numbers` | `stage1_encode_decode.py` | Turns text into numbers and back |
| `03-a-tiny-neural-net` | `stage2_tiny_net.py` | Gives every letter a card of numbers, then scores every letter |
| `04-how-wrong-are-we` | `stage3_loss.py` | Measures how wrong the guesses are (the loss) |
| `05-who-is-to-blame` | `stage3_blame_way1.py` | Finds the blame of a card, the first way |
| `05-who-is-to-blame` | `stage3_blame_measure.py` | Checks that blame by changing one number |
| `06-the-clue-cards-count-twice` | `stage3_blame.py` | Adds the second way, for the cards in the clue |
| `07-changing-the-numbers` | `stage3_train.py` | Changes the numbers, round after round |

`data/data.txt` is the tiny text we learn from.

## Run a script

From the repository folder, for example:

```
python3 07-changing-the-numbers/stage3_train.py
```
