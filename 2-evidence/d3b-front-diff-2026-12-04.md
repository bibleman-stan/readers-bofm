# SEAM_D3B_FRONT (D3b only before a fronted frame) - every read-aloud line it changes

**7 verses** (oral band).

SEAM_D3B_FRONT (default off; atu-method 2026-12-04, framework l.104): D3b scores only a fronted time / place frame, at the break BEFORE it - the frame opens the second line (only connectives before it) and the clause it frames opens on that line too, and is a predication. Calibrated in-script: must-find Mosiah 18:7 before "after many days"; must-not Jacob 6:7 "/ all the day long", 3 Ne 28:1 "/ after that I am gone", 2 Ne 30:18 "/ shall at that day", Alma 1:2 "/ there was a man" (all pass). Silent band: 8 verses. Notes for the read: (1) Mosiah 29:45 and Mormon 1:6 lose a D3b given to "years" in "being … years old" (no time frame); Mormon 1:6 no longer leaves "And it came to pass that I," alone. (2) Alma 12:13 and Alma 33:22 lose D3b on the "then" of an if … then: the clause it opens began before the break (the fronted if-clause is its own), so by l.104 the frame there is the if-clause, which keeps S-a default. Alma 12:13 then joins only because its seam carries a spurious result join-default: the parse hangs "insomuch" (of "insomuch that it has not been found in us,", line 1) on "awful", so "/ then will our state be awful" reads as opening on it. A switch counting openers only from the break was tried and dropped (it opened cuts inside purpose clauses: Ether 9:33 "that whoso should attempt to pass / might fall", Alma 30:53 "insomuch that I / verily believed"); the parse fault is queued for a61. Tool: `5-machinery/scripts/band_diff.py`.

## 2nephi 30:18

before:

    Wherefore, all things which have been revealed unto the children of men
    shall at that day be revealed;
    and Satan shall have power over the hearts of the children of men no more, for a long time.
    And now, my beloved brethren, I make an end of my sayings.

after:

    Wherefore, all things which have been revealed unto the children of men shall at that day be revealed;
    and Satan shall have power over the hearts of the children of men no more, for a long time.
    And now, my beloved brethren, I make an end of my sayings.

## jacob 6:7

before:

    For behold, after ye have been nourished by the good word of God
    all the day long,
    will ye bring forth evil fruit,
    that ye must be hewn down and cast into the fire?

after:

    For behold, after ye have been nourished by the good word of God all the day long,
    will ye bring forth evil fruit,
    that ye must be hewn down and cast into the fire?

## mosiah 29:45

before:

    And now it came to pass that his father died,
    being eighty and two years old,
    having lived to fulfil the commandments of God.

after:

    And now it came to pass that his father died, being eighty and two years old,
    having lived to fulfil the commandments of God.

## alma 12:13

before:

    Then if our hearts have been hardened,
    yea, if we have hardened our hearts against the word,
    insomuch that it has not been found in us,
    then will our state be awful,
    for then we shall be condemned.

after:

    Then if our hearts have been hardened,
    yea, if we have hardened our hearts against the word,
    insomuch that it has not been found in us, then will our state be awful,
    for then we shall be condemned.

## alma 33:22

before:

    If so, wo shall come upon you;
    but if not so,
    then cast about your eyes
    and begin to believe in the Son of God, that he will come to redeem his people,
    and that he shall suffer and die to atone for their sins;
    and that he shall rise again from the dead, which shall bring to pass the resurrection, that all men shall stand before him,
    to be judged at the last and judgment day, according to their works.

after:

    If so, wo shall come upon you;
    but if not so, then cast about your eyes
    and begin to believe in the Son of God, that he will come to redeem his people,
    and that he shall suffer and die to atone for their sins;
    and that he shall rise again from the dead, which shall bring to pass the resurrection, that all men shall stand before him,
    to be judged at the last and judgment day, according to their works.

## 3nephi 28:1

before:

    And it came to pass when Jesus had said these words,
    he spake unto his disciples, one by one,
    saying unto them:
    What is it that ye desire of me,
    after that I am gone to the Father?

after:

    And it came to pass when Jesus had said these words,
    he spake unto his disciples, one by one,
    saying unto them:
    What is it that ye desire of me, after that I am gone to the Father?

## mormon 1:6

before:

    And it came to pass that I,
    being eleven years old,
    was carried by my father into the land southward,
    even to the land of Zarahemla.

after:

    And it came to pass that I, being eleven years old,
    was carried by my father into the land southward,
    even to the land of Zarahemla.

