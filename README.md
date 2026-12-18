# Triplet Tile Puzzle Scorer

Score three-letter tile combinations against a user-defined puzzle dictionary and score table.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Enter a rack of 3–32 ASCII letters, a nonnegative point value for every rack letter, a dictionary of allowed three-letter entries, and the plays to check. The sample uses an invented puzzle dictionary. Matching ignores case. Every play tests the same original rack and a repeated entry is flagged. Letter quantities matter when a play uses the same tile more than once.

Scores are the sum of the three tile values. Unaccepted plays retain their reasons in the JSON report without contributing to the ranking. Accepted plays are ordered by descending points with alphabetical ordering for ties.

## Report field `top_words`

List all accepted words tied for first place in alphabetical order. JSON input supports UTF-8 with or without a byte order mark.
