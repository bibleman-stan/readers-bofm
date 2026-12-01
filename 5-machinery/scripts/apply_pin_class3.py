"""a53 Class 3 (Stan 2026-12-01: "give me a better criterion … based on our method as it stands;
i will weigh in as A weight"): where the method breaks and the pin joins (criterion tests 5–6
and the m40 exception, 2-evidence/a53-class3-criterion-2026-12-01.md), the pin takes the
break. Places are named by verse and the words that open the new line; each is located in
private/pin-class-places.json. Prints every place; writes the pins only with --write.
    PYTHONPATH=../atu-method .venv/Scripts/python.exe 5-machinery/scripts/apply_pin_class3.py [--write]
"""
import argparse, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
PINS = REPO / "data" / "text-files" / "v4-editorial" / "overrides.json"
PLACES = REPO / "private" / "pin-class-places.json"

# (verse, the first words of the new line) - criterion test in the comment
BREAK = [
    ("1nephi 17:30", "and blinded their minds"),          # 5 a30 member
    ("1nephi 17:30", "and reviled against Moses"),        # 5
    ("1nephi 10:17", "and also the things which he spake"),  # m40 both heavy
    ("1nephi 10:6", "and ever would be"),                 # 5
    ("2nephi 9:53", "and how great his condescensions"),  # 6 parallel clause
    ("2nephi 28:16", "and say that it is"),               # 5
    ("3nephi 4:10", "and did supplicate him"),            # 5
    ("3nephi 24:14", "and what doth it profit"),          # 6
    ("3nephi 6:17", "and to do whatsoever iniquity"),     # m40 both heavy
    ("3nephi 4:13", "and did slay them"),                 # 5
    ("3nephi 13:25", "or what ye shall drink"),           # 6
    ("3nephi 11:5", "and did open their ears"),           # 5
    ("alma 34:36", "but in the hearts of the righteous"),  # 6
    ("alma 32:42", "neither shall ye thirst"),            # 6
    ("alma 55:24", "and took possession of the city"),    # 5
    ("alma 55:24", "and caused that all the prisoners"),  # 5
    ("alma 1:4", "and had also redeemed all men"),        # 5
    ("alma 27:26", "and took possession of the land"),    # 5
    ("alma 13:25", "in it I will rejoice"),               # 6
    ("jacob 3:5", "and concubines they should have none"),  # 6
    ("mosiah 27:30", "and denied that which had been spoken"),  # 5
]
# moved to test 1 (guard) on reading: Jacob 2:20 "those of you which … ‖ what say ye of it" and
# Ether 5:4 "the testimony of three … his word, ‖ of which the Father …" would leave a line that
# is only a dislocated subject phrase; 3 Nephi 6:17 "should--and ‖ thus" is held (the break sits
# after the "and", a rule defect in where the break falls)


def al(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    places = json.loads(PLACES.read_text(encoding="utf-8"))["RULES-BREAK|PARATACTIC|other"]
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    done = 0
    for ref, opening in sorted(BREAK, key=lambda z: z[0]):
        x = next((p for p in places if p["ref"] == ref and al(p["right"]).startswith(al(opening))), None)
        assert x is not None, f"place not found: {ref} '{opening}'"
        L = pins[ref]
        acc = 0
        for i, ln in enumerate(L):
            if acc < x["pos"] < acc + len(al(ln)):
                need, n, cut = x["pos"] - acc, 0, None
                for j, ch in enumerate(ln):
                    n += ch.isalnum()
                    if ch.isalnum() and n == need:
                        cut = j + 1
                        while cut < len(ln) and not ln[cut].isalnum() and ln[cut] != "-":
                            cut += 1
                        break
                left, right = ln[:cut].rstrip(), ln[cut:].lstrip()
                assert al(right).startswith(al(opening)), f"{ref}: cut lands at '{right[:30]}'"
                assert len(left.split()) >= 3 and len(right.split()) >= 3, f"{ref}: a line under 3 words"
                print(f"BREAK {ref}: …{' '.join(left.split()[-5:])} / {' '.join(right.split()[:7])}…")
                L[i:i + 1] = [left, right]
                done += 1
                break
            acc += len(al(ln))
        else:
            raise AssertionError(f"{ref}: position {x['pos']} is already a break in the pin")
    print(f"== {done} of {len(BREAK)} breaks placed")
    if a.write:
        raw = PINS.read_text(encoding="utf-8")
        PINS.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""),
                        encoding="utf-8")


if __name__ == "__main__":
    main()
