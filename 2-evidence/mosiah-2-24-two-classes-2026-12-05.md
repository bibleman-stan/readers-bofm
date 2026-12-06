# Mosiah 2:24 (Stan 2026-12-05): two classes, sized

Stan: *"and are, and will be, forever and ever; therefore, of what have ye to boast? - I thought questions get their own line"*.

## The published line, traced

The parse hangs the question's verb *have* as conj of *indebted* - a fourth member of *ye are still indebted … and are, and will be* - though it has no coordinator, its own subject, and its own mood (*have ye*, an inverted question), linked only by the conjunct adverb *therefore*. So the seam before *therefore* is typed S-b (a series member), and w48's all-or-none weight (-2: "a member cannot stand as a line") keeps it joined. Same on the pre-fold parse. With *have* as parataxis (in memory only) the seam is S-a rank 3 and the engine builds *and are, and will be, forever and ever; / therefore, of what have ye to boast?* - the layout Stan expects.

## Class 1 (parse): a clause conjunct with its own subject and no coordinator

On the live parse: **198** conj tokens with their own subject and no cc child; 17 of them have the verb or an operator before the subject (questions, and imperatives with *ye*). For the parse audit (atu-method): which of these are asyndetic coordination (UD conj) and which are clauses set side by side (UD parataxis), as Mosiah 2:24's question is.

## Class 2 (engine): a line that ends on a lone interrogative or linking word whose clause follows

Structural count (`class_size_asyndetic_conj.py`: the line's last word is an advmod / discourse word whose head is on the next line, the only word of its clause on its line; no punctuation, no word list). **Published v5: 13** - FW-BAR-LINEEND forbids ending a line on "a relative or interrogative word on its own", and these are live:

- 1nephi 15:14 | how | come
- 2nephi 7:4 | how | speak
- 2nephi 28:21 | yea | prospereth
- 2nephi 30:4 | how | came
- mosiah 21:31 | whither | fled
- alma 7:12 | how | succor
- alma 39:17 | why | known
- alma 58:34 | why | received
- helaman 10:4 | how | declared
- 3nephi 6:17 | whithersoever | carry
- 3nephi 14:11 | how | give
- 3nephi 16:1 | whither | been
- moroni 1:3 | whithersoever | can

On the folded parse's default build: 8 (including Mosiah 2:24's *therefore, / of what*, which is held and not live).
