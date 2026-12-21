# LLM from scratch

Code for the "LLM from scratch" article series. We build a tiny language model from the bottom up, one stage at a time, using characters as tokens in the early lessons.

You need Python 3.8 or newer. No other packages.

## Layout

The code is grouped by part (one article each). A stage gets its own folder only when it grows beyond one file.

```
data/
  data.txt                  The tiny text we learn from
part1/                          Introduction and Stage 1
  stage0_counting.py            Stage 0: count which letter follows which
  stage1_encode_decode.py       Stage 1: turn text into numbers and back
part2/                          Stage 2
  stage2_tiny_net.py            Stage 2: a tiny neural net (cards, scores, percentages)
```

| Part | Stage | File | What it does |
|------|-------|------|--------------|
| 1 | 0 | `part1/stage0_counting.py` | Counts which letter follows which, then writes text from the counts |
| 1 | 1 | `part1/stage1_encode_decode.py` | Turns text into numbers and back |
| 2 | 2 | `part2/stage2_tiny_net.py` | A cabinet of number cards that scores every letter, with 1 and 2 numbers per card |

## Run a stage

From the repository folder:

```
python3 part1/stage0_counting.py
python3 part1/stage1_encode_decode.py
python3 part2/stage2_tiny_net.py
```
