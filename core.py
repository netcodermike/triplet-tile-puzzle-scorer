"""Check and rank three-letter puzzle entries using an editable rack and lexicon."""

from collections import Counter
from string import ascii_uppercase

LETTERS = set(ascii_uppercase)


def letters(value, field, low, high):
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string.")
    value = value.strip()
    if not value.isascii() or not low <= len(value) <= high or not set(value.upper()) <= LETTERS:
        raise ValueError(f"{field} must contain {low}-{high} ASCII letters.")
    return value.upper()


def analyze(data):
    rack = letters(data.get("rack"), "rack", 3, 32)
    inventory = Counter(rack)
    source = data.get("letter_values")
    if not isinstance(source, dict) or not source:
        raise ValueError("letter_values must be a nonempty map of letters to points.")
    values = {}
    for key, value in source.items():
        key = letters(key, "point-table key", 1, 1)
        if key in values:
            raise ValueError(f"duplicate point-table letter {key}")
        if type(value) is not int or not 0 <= value <= 1000:
            raise ValueError(f"points for {key} must be a whole number from 0 to 1000")
        values[key] = value
    if not set(rack) <= values.keys():
        raise ValueError("assign every letter in the rack a point value")

    dictionary = data.get("dictionary")
    plays = data.get("plays")
    if not isinstance(dictionary, list) or not dictionary or not isinstance(plays, list):
        raise ValueError("dictionary must be a nonempty list and plays must be a list.")
    allowed = {letters(word, "dictionary entry", 3, 3) for word in dictionary}
    results = []
    accepted = []
    seen = set()
    for entry in plays:
        word = letters(entry, "play", 3, 3)
        shortage = Counter(word) - inventory
        reasons = []
        if word in seen:
            reasons.append("already tried")
        if word not in allowed:
            reasons.append("not in dictionary")
        if shortage:
            reasons.append("missing " + ", ".join(f"{letter} x{count}" for letter, count in sorted(shortage.items())))
        score = None if reasons else sum(values[letter] for letter in word)
        results.append({"word": word, "points": score, "issues": reasons})
        if score is not None:
            accepted.append({"word": word, "points": score})
        seen.add(word)
    accepted.sort(key=lambda row: (-row["points"], row["word"]))
    return {"top_words": [row["word"] for row in accepted if row["points"] == accepted[0]["points"]],
            "rack": rack, "submissions": results, "ranking": accepted}


def render(report):
    lines = [f'Rack  {" ".join(report["rack"])}    Entries  {len(report["submissions"])}', "", "Entry     Result"]
    for row in report["submissions"][:11]:
        result = ", ".join(row["issues"]) if row["issues"] else f'{row["points"]} points'
        lines.append(f'{row["word"]:5}     {result}')
    if report["ranking"]:
        best = report["ranking"][0]
        lines.extend(["", f'Best entry  {best["word"]}  ({best["points"]} points)'])
    if len(report["submissions"]) > 11:
        lines.append("See the JSON report for all entries.")
    lines.append(f'Top words: {report["top_words"]}')
    return "\n".join(lines)
