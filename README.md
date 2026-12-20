# LLM from scratch

Code for the "LLM from scratch" article series. We build a tiny language model from the bottom up, one stage at a time, using characters as tokens in the early lessons.

You need Python 3.8 or newer. No other packages.

| File | Stage | What it does |
|------|-------|--------------|
| `data.txt` | all | The tiny text we learn from |
| `stage0_counting.py` | 0 | Counts which letter follows which, then writes text from the counts |
| `stage1_encode_decode.py` | 1 | Turns text into numbers and back |

Run a stage from this folder:

```
python3 stage0_counting.py
python3 stage1_encode_decode.py
```
