"""Smallest Sweetheart: one warm turn of an offline companion.

Reads the single case JSON from MAKEFUN_INPUT_DIR (default /input) and
writes one JSON line to MAKEFUN_OUTPUT_DIR (default /output).

The reply always carries the given name and one word from the given mood's
list, recalls every name from each history line the message brings up, and
never repeats the last companion line word for word. remember lists every
name the message itself gives.
"""
import json
import os
import re

IN_ENV = "MAKEFUN_INPUT_DIR"
OUT_ENV = "MAKEFUN_OUTPUT_DIR"
DEFAULT_IN = "/input"
DEFAULT_OUT = "/output"

WORD = re.compile(r"[^\W_]+")
MIN_LINK = 3  # a shared word shorter than this never brings a line up

MOODS = {
    "happy": ("yay", "wonderful", "delighted", "celebrate", "glad", "sunshine"),
    "sad": ("sorry", "hug", "comfort", "gentle", "tissues", "heart"),
    "tired": ("rest", "nap", "cozy", "recharge", "cheer", "pillow"),
    "anxious": ("breathe", "steady", "safe", "calm", "slowly", "grounded"),
    "angry": ("vent", "unfair", "fuming", "rant", "frustrating", "steam"),
    "excited": ("thrilling", "buzzing", "woohoo", "eager", "ecstatic", "hype"),
    "lonely": ("company", "together", "friend", "beside", "alone", "visit"),
    "bored": ("game", "puzzle", "adventure", "explore", "riddle", "quest"),
}

TEMPLATE = "Oh %s, %s! I'm here for you."


def words(text):
    return WORD.findall(text)


def is_name(word):
    return word != "I" and word[0].isupper()


def read_case(folder):
    files = sorted(name for name in os.listdir(folder) if name.endswith(".in"))
    path = os.path.join(folder, files[0])
    with open(path, encoding="utf-8") as handle:
        return files[0][:-3], json.load(handle)


def brought_up(user_lines, message):
    """User lines sharing a word of 3+ chars with the message."""
    shared = {w.lower() for w in words(message) if len(w) >= MIN_LINK}
    kept = []
    for line in user_lines:
        if any(len(w) >= MIN_LINK and w.lower() in shared for w in words(line)):
            kept.append(line)
    return kept


def names_of(lines):
    """Names in order of first appearance, each once."""
    seen = []
    for line in lines:
        for word in words(line):
            if is_name(word) and word not in seen:
                seen.append(word)
    return seen


def list_names(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def word_seq(text):
    return " ".join(w.lower() for w in words(text))


def make_reply(name, mood, recalled, previous):
    """First candidate whose word sequence differs from the last reply."""
    for mood_word in MOODS[mood]:
        for tail in ("", " again"):
            reply = TEMPLATE % (name, mood_word)
            if recalled:
                reply += " I remember %s." % list_names(recalled)
            reply += tail
            if previous is None or word_seq(reply) != word_seq(previous):
                return reply
    return TEMPLATE % (name, MOODS[mood][0])


def solve(case):
    name = case["name"]
    mood = case["mood"]
    history = case["history"]
    message = case["message"]
    user_lines = [h[6:] for h in history if h.startswith("user: ")]
    companion = [h[11:] for h in history if h.startswith("companion: ")]
    recalled = names_of(brought_up(user_lines, message))
    remember = ["mentioned " + w for w in names_of([message])]
    previous = companion[-1] if companion else None
    return {"reply": make_reply(name, mood, recalled, previous),
            "remember": remember}


def main():
    in_dir = os.environ.get(IN_ENV, DEFAULT_IN)
    out_dir = os.environ.get(OUT_ENV, DEFAULT_OUT)
    case_id, case = read_case(in_dir)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, case_id + ".out")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(solve(case), ensure_ascii=False) + "\n")


main()
