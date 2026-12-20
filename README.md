# LLM from scratch

Code for the "LLM from scratch" article series. We build a tiny language model from the bottom up, one stage at a time, using characters as tokens in the early lessons.

You need Python 3.8 or newer. No other packages.

## Layout

The code is grouped by part (one article each) and then by stage inside the part.

```
data/
  data.txt                  The tiny text we learn from
part1/                      Part 1: Introduction and Stage 1
  stage0/counting.py        Stage 0: count which letter follows which
  stage1/encode_decode.py   Stage 1: turn text into numbers and back
```

| Part | Stage | File | What it does |
|------|-------|------|--------------|
| 1 | 0 | `part1/stage0/counting.py` | Counts which letter follows which, then writes text from the counts |
| 1 | 1 | `part1/stage1/encode_decode.py` | Turns text into numbers and back |

## Run a stage

From the repository folder:

```
python3 part1/stage0/counting.py
python3 part1/stage1/encode_decode.py
```
