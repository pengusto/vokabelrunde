<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/vokabelrunde-penguin-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/vokabelrunde-penguin-light.png">
  <img src="assets/vokabelrunde-penguin-light.png" alt="Vokabelrunde: a friendly penguin turns English and German vocabulary cards in a circular fan, including tree and Baum." width="100%">
</picture>

<h1 align="center">Vokabelrunde</h1>

<p align="center">
  <strong>Five words. A little recall. One more round?</strong><br>
  English-to-German vocabulary practice in your terminal.
</p>

<p align="center">
  <a href="#take-a-round">Try it</a> ·
  <a href="https://www.youtube.com/watch?v=3rVBuE747-o">Original video</a> ·
  <a href="vocabulary.json">Word list</a> ·
  <a href="LICENSE">MIT License</a>
</p>

## Small rounds, familiar words

Start with an English word, type its German translation and get feedback straight away. Review the full list first, or jump into a random round. Vokabelrunde is a small, readable Python project for German learners and anyone learning to build a CLI.

| Review | Recall | Reflect |
| :--- | :--- | :--- |
| Browse **100 words** with emoji cues. | Pick your round length. Words are sampled without repetition. | Get the translation immediately after a miss, then retry missed cards once. |

## One more try

Each prompt shows your progress. If you miss a word, you see its German translation immediately. At the end of an interactive round, choose `y` to retry just the missed cards once. The retry has its own score; it never replaces your original result. Press Enter to skip it. A tiny penguin reacts once after the final score. The retry offer and mascot are both skipped when input or output is redirected.

## A round in motion

![A real terminal round: tree is missed, Baum is revealed immediately, the same card is answered correctly on retry, and a sunglasses penguin celebrates the comeback.](assets/terminal-retry.gif)

*Real CLI output using a synthetic one-card deck.* [Original two-word demo](assets/terminal-demo.gif) · [Original transcript](assets/demo.txt)

To re-record the current retry flow, run `vhs demo/retry.tape` from the repository
root with [Charm VHS](https://github.com/charmbracelet/vhs), FFmpeg and ttyd installed.
The tape writes `demo/retry.gif` and `demo/retry.png` locally without changing
your vocabulary. These recording tools are optional and are not needed to play
or test the trainer. Tested with VHS 0.12.1.

## Take a round

**Python 3. No runtime packages, account or API key.**

```sh
git clone https://github.com/pengusto/vokabelrunde.git
cd vokabelrunde
python3 project.py challenge --num 5
```

The program looks for `vocabulary.json` next to `project.py`. On Windows, use `py` instead of `python3` if that is your Python launcher. These commands were checked with Python 3.14.7.

| In the mood for… | Run |
| :--- | :--- |
| A look at the word list | `python3 project.py vocab` |
| The default 10-word round | `python3 project.py` |
| A longer, 15-word round | `python3 project.py challenge --num 15` |
| A round without the retry prompt | `python3 project.py challenge --num 5 --no-retry` |
| Command help | `python3 project.py --help` |

There is **no timer or saved progress**. Use a positive integer for `--num`; requesting more words than available uses the whole list. Ctrl+C leaves a round early without saving unfinished results. Set `NO_COLOR=1` for plain terminal output.

## Close enough? Sometimes.

Answers are trimmed and checked case-insensitively against one stored translation. A character similarity score of **0.9 or higher** counts as correct.

This can forgive small differences, but it does not understand meaning. Short-word typos may still fail; synonyms, articles, plurals and alternative spellings are not automatically recognized. The word list shows the expected form.

<details>
<summary><strong>Add your own words</strong></summary>

Edit [vocabulary.json](vocabulary.json), keeping the existing JSON array and UTF-8 encoding. Each object needs `english` and `german`; `emoji` is optional:

```json
{"english": "friend", "german": "Freund", "emoji": "🤝"}
```

Restart the program after changes. The included 100 entries are a practice aid, not a comprehensive dictionary; suggestions for ambiguous translations are welcome.

</details>

<details>
<summary><strong>Explore the code and run the tests</strong></summary>

[project.py](project.py) contains the trainer: `argparse` handles commands, `random.sample` picks words and `difflib.SequenceMatcher` checks answers. All are part of Python's standard library.

[Terminal-flow tests](test_project.py) cover answer checking, the retry path, piped input, argument validation and launching from another directory. Run them with Python 3.10 or later; no test packages are required:

```sh
python3 -m unittest -v
```

</details>

## Made for practice

A standalone terminal trainer by **Enis Uysal / [pengusto](https://github.com/pengusto)**. The [original project note](infos.md) dates the demo recording to March 2025. No maintenance schedule or release compatibility matrix is declared.

Found an unclear word or an unexpected result? [Open an issue](https://github.com/pengusto/vokabelrunde/issues) with your command, Python version and expected result.

Code, documentation, included vocabulary and the original README graphics are under the [MIT License](LICENSE), copyright © 2026 Enis Uysal. The linked video is outside this repository license. [Visual sources and rendering notes](assets/README.md).
