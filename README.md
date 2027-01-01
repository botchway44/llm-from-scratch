# LLM from scratch

A **language model** guesses what comes next in a text. Inside, it is many numbers, and a fixed way to calculate with them. A computer program does the calculation. ChatGPT and Claude are built around very large language models.

Here we build a very small one, so that you can see every number. **You will not get a chatbot that you can use.** You will learn the main ideas behind the large ones, each with a simple comparison from daily life.

Think of a toy car made to show how an engine works. You cannot drive it to town. But you can open it, turn each part, and see what that part does.

This is the code for the article series. **[Read the series](https://ebotwe.dev/writing/series/llm-from-scratch)**, or start with the [introduction](https://ebotwe.dev/writing/llm-from-scratch-introduction).

## The idea in one picture

You read `the cat sat on the` and you can guess the next word. Our machine does a smaller job: it guesses the **next letter**. From article 3 on, it reads **4 letters** first.

```text
  the␣          →        ?
  4 letters we give      the letter it must guess   (here: c, as in "the cat")
  (the clue)             (the answer)
```

`␣` means a space.

The machine has no rules about English. It only has numbers. At the start the numbers are random, so the guesses are bad. Then we measure how bad, find which numbers caused it, and change them.

```text
  guess  →  how wrong?  →  which numbers are to blame?  →  change them  →  guess again
```

## The text it learns from

One small file, [`data/data.txt`](data/data.txt), with 409 characters:

```text
the little cat sat on the mat. the little dog ran to the cat.
```

From article 8 on, some scripts also read a bigger file, [`data/big.txt`](data/big.txt), with about 20,000 characters. It is made from the same 24 letters and the same kind of words, by [`data/make_big_text.py`](data/make_big_text.py).

## The articles and their code

Each folder belongs to one article. The number shows the reading order. Each script uses our small library ([install it first](#start-here)). In each folder, `by-hand` holds the same script with every step written out, and the top of most of those says what it does and what you will see.

| Article | The question | Code |
|---|---|---|
| [1. Introduction](https://ebotwe.dev/writing/llm-from-scratch-introduction) | Can counting alone write text? | [`01-introduction`](01-introduction) |
| [2. Turn text into numbers](https://ebotwe.dev/writing/llm-from-scratch-numbers) | How does a computer read letters? | [`02-turn-text-into-numbers`](02-turn-text-into-numbers) |
| [3. A tiny neural net](https://ebotwe.dev/writing/llm-from-scratch-a-tiny-neural-net) | How can numbers make a guess? | [`03-a-tiny-neural-net`](03-a-tiny-neural-net) |
| [4. How wrong are we?](https://ebotwe.dev/writing/llm-from-scratch-how-wrong-are-we) | How do we measure a bad guess? | [`04-how-wrong-are-we`](04-how-wrong-are-we) |
| [5. Who is to blame?](https://ebotwe.dev/writing/llm-from-scratch-who-is-to-blame) | Which numbers made the guess bad? | [`05-who-is-to-blame`](05-who-is-to-blame) |
| [6. The clue cards count twice](https://ebotwe.dev/writing/llm-from-scratch-the-clue-cards) | What did we miss? | [`06-the-clue-cards-count-twice`](06-the-clue-cards-count-twice) |
| [7. Changing the numbers](https://ebotwe.dev/writing/llm-from-scratch-changing-the-numbers) | How does the machine learn? | [`07-changing-the-numbers`](07-changing-the-numbers) |
| [8. More text, or two cards?](https://ebotwe.dev/writing/llm-from-scratch-more-text-or-two-cards) | What helps the machine use the clue? | [`08-more-text-or-two-cards`](08-more-text-or-two-cards) |
| [9. Keep the order](https://ebotwe.dev/writing/llm-from-scratch-keep-the-order) | Does the order of the letters matter? | [`09-keep-the-order`](09-keep-the-order) |
| [10. What we built](https://ebotwe.dev/writing/llm-from-scratch-what-we-built) | What did we build, and how big is it? | [`10-what-we-built`](10-what-we-built) |
| [11. Practice text and new text](https://ebotwe.dev/writing/llm-from-scratch-practice-and-new-text) | Does it work on text it never practised? | [`14-practice-and-new-text`](14-practice-and-new-text) |
| [12. How can numbers hold a word?](https://ebotwe.dev/writing/llm-from-scratch-numbers-hold-a-word) | How can a few numbers build any word? | [`15-numbers-hold-a-word`](15-numbers-hold-a-word) |
| [13. The real names, and today's systems](https://ebotwe.dev/writing/llm-from-scratch-real-names) | What do other people call these things? | [`16-real-names`](16-real-names) |
| [Worksheet: one card](https://ebotwe.dev/writing/llm-from-scratch-worksheet-one-card) | Can you do the sums by hand? | [`11-worksheet-one-card`](11-worksheet-one-card) |
| [Worksheet: two cards](https://ebotwe.dev/writing/llm-from-scratch-worksheet-two-cards) | What changes with two cards? | [`12-worksheet-two-cards`](12-worksheet-two-cards) |
| [Worksheet: eight numbers](https://ebotwe.dev/writing/llm-from-scratch-worksheet-eight-numbers) | What does the best card machine calculate? | [`13-worksheet-eight-numbers`](13-worksheet-eight-numbers) |

<a id="run-a-script"></a>

## Start here

You need **Python** 3.9 or newer, from [python.org](https://www.python.org/downloads/), and **Git**, from [git-scm.com](https://git-scm.com/downloads). Type these lines into a terminal, one at a time.

1. Download the code and go into it.

   ```
   git clone https://github.com/botchway44/llm-from-scratch.git
   cd llm-from-scratch
   ```

2. Make a place for this project's packages, and turn it on.

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, type `python -m venv .venv` and then `.venv\Scripts\activate`.

3. Install the library.

   ```
   pip install visual-machines
   ```

4. Run a script.

   ```
   python3 07-changing-the-numbers/stage3_train.py
   ```

Next time, do the `source` line in step 2 again before you run a script.

## The library

A **library** is code that somebody has already written, so that you can use it in your own program. Ours is called [`visual-machines`](https://pypi.org/project/visual-machines/). You install it as `visual-machines` and you use it as `machine`.

Make a file called `first.py` with these lines, and run it with `python3 first.py`:

```python
from machine import *

machine = load(Models.SANKOFA_8)     # a machine that has already learned
print(machine.guess("the "))         # the next letter: c
```

It prints `c`. The library keeps the code short, and the articles explain the maths inside each call.

## The other ways to run

You can run the code inside each article in your browser, with the **Run this code** button. You install nothing.

Each folder also has the same script with every step written out. It does not use the library:

```
python3 07-changing-the-numbers/by-hand/stage3_train.py
```

In the file names, `stage0` to `stage3` are the big steps of the machine: counting, numbers, a tiny neural net, and **training** (changing the numbers until the guesses get better). Training takes several articles, so several files start with `stage3`.

The code has the [MIT license](LICENSE).

## Questions and mistakes

Did you find a mistake, in an article or in the code? Is something hard to understand? [Open an issue](https://github.com/botchway44/llm-from-scratch/issues/new). An **issue** is a public note on GitHub. You need a free GitHub account.

It helps if you write:

* which article or file
* the sentence or line
* what you expected, and what you saw

No question is too simple. If one part is hard for you, it is probably hard for other readers too.
