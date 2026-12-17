"""Local English extractive summarizer and gap-fill question generator."""
import math
import random
import re
from collections import Counter

STOP = set("""the and but for are was were has have had its this that these those
from into with when then than can could would should may might will also such
their they them there which what where how why who our your you his her she
each other some any not all both only more most very many one two three
been being through between about using used use helps does while during
over under without example often called like make makes""".split())


def analyze(source, length):
    sentences = list(dict.fromkeys(s.strip() for s in
        re.split(r'(?<=[.!?])\s+|[\r\n]+', source) if s.strip()))
    counts = [Counter(w for w in re.findall(r"[a-z]{3,}", s.lower())
                      if w not in STOP) for s in sentences]
    df = Counter(w for row in counts for w in row)
    if len(df) < 4 or sum(bool(row) for row in counts) < 2:
        raise ValueError("Include at least two English sentences with four different content words.")

    # Treat each sentence as a document. Smooth IDF to retain shared terms.
    weights = {w: 1 + math.log((1 + len(sentences)) / (1 + n)) for w, n in df.items()}
    totals = Counter()
    for row in counts:
        totals.update({w: (1 + math.log(n)) * weights[w] for w, n in row.items()})
    terms = sorted(df, key=totals.get, reverse=True)

    def relevance(i):
        row = counts[i]
        return sum(totals[w] for w in row) / math.sqrt(max(1, len(row)))

    ranked = sorted((i for i, row in enumerate(counts) if row), key=relevance, reverse=True)
    summary = [sentences[i] for i in sorted(ranked[:length])]
    questions, used = [], set()
    for i in ranked:
        for word in terms:
            if word in used or word not in counts[i]:
                continue
            prompt, hits = re.subn(r'\b' + word + r'\b', '______', sentences[i], flags=re.I)
            if hits and len(counts[i]) >= 2:
                pool = [w for w in terms if w not in counts[i]]
                if len(pool) < 3:
                    pool = [w for w in terms if w != word]
                choices = [word] + random.sample(pool[:20], 3)
                random.shuffle(choices)
                questions.append(dict(prompt=prompt, choices=choices, answer=word))
                used.add(word)
                break
        if len(questions) == 5:
            break
    if not questions:
        raise ValueError("Try longer sentences with several meaningful English words each.")
    return dict(summary=summary, keywords=terms[:10], questions=questions)
