import re
def per_verse(lines):
    out, cur = {}, None
    for ln in lines:
        ln = ln.rstrip("\n")
        if re.fullmatch(r"\d+:\d+", ln.strip()):
            cur = ln.strip(); out[cur] = []
        elif ln.strip() and cur:
            out[cur].append(ln)
    return out
