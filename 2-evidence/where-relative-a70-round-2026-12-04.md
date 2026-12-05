# Where-relatives - a70 round (two blind readers, punctuation-stripped) and the settled band diff

> **SUPERSEDED in part (atu-method 2026-12-04).** The reading below that an identifying relative "is barred from its head (l.80), so the line joins" was corrected: l.80's bar holds only inside the relative's clause; a relative that ENDS its clause is w87 (b)'s length-weighted seam (identifying leans to a join, describing to a break). The six clause-final joins this page shows (1 Ne 5:20, Mosiah 2:27, Hel 8:12, 3 Ne 21:27, 3 Ne 21:28, 3 Ne 27:3) were reverted in increment 24 (640b277) and are held. The readers' verdicts stand; the layouts argued below do not.

atu-method 2026-12-04 (ledger WHERE_RELATIVE_MISPARSE): the 19 verses SEAM_WHERE_REL reaches besides Stan's pinned 1 Ne 5:8. Two blind Sonnet readers on punctuation-stripped text (m95), each labelling identifies / describes / other_head; both read all 19 (receipts). Inputs and verdicts merged into `data/text-files/v3-adjudication/describe-identify.json` (a new run; agreed verdicts settle, the rest stay undecided).

**Agreed 15 of 19:** identifies 9, describes 5, other head 1 (2 Ne 31:21: both readers put the clause on "name", not the marked "heaven" - the repair's nearest-noun head is wrong there; recorded undecided). **Split 4, to Stan's v4 list with both readings:** Mosiah 23:13 and Alma 61:21 ("this / that liberty wherewith"), Alma 34:33 ("the night of darkness wherein"), 3 Ne 12:30 ("these things wherein").

| verse | head + word | verdict | reader A | reader B |
|---|---|---|---|---|
| 1nephi 5:20 | commandments wherewith | **identifies** | identifies: Which commandments? Those the Lord commanded them (the specific ones given to them), picked out by the clause. | identifies: Which commandments? The ones the Lord had commanded us, so the clause fixes the set. |
| 1nephi 17:3 | means whereby | **identifies** | identifies: Means 'whereby they can accomplish the thing' is bare indefinite 'means' defined by the clause. | identifies: The 'means' is defined by what it enables, namely means by which they can accomplish the thing. The clause says what kind of means. |
| 2nephi 31:21 | heaven whereby | **other head** | other_head: The clause belongs to 'name' (and 'way'), not 'heaven'; it identifies 'name'. | other_head: The clause modifies 'name' (no other name given under heaven by which man can be saved), not 'heaven', and it identifies that name. |
| mosiah 2:27 | things whereof | **identifies** | identifies: The 'things' are those which he commanded concerning you; the clause says which things. | identifies: Which things? Those of which he has commanded me, so the clause specifies them. |
| mosiah 3:24 | day whereof | **describes** | describes: The clause attaches to the marked 'day' (judgment day), a known specific day, and adds information about it. | describes: 'The judgment day' is already a fixed referent, and the clause adds that on it they shall be judged. |
| mosiah 5:4 | knowledge whereby | **describes** | describes: 'This great knowledge' is already specific and known; 'and by it we rejoice' can be inserted. | describes: 'This great knowledge' is already fixed by 'this', and the clause adds that by it we rejoice. |
| mosiah 7:10 | cause whereby | **identifies** | identifies: 'The cause' is specified by the clause: the cause by which you were so bold. | identifies: Which cause? The one by which ye were so bold, so the clause supplies the cause sought. |
| mosiah 23:13 | liberty wherewith | **split** | describes: 'This liberty' is already a known specific thing; the clause adds that they were made free by it. | identifies: Which liberty? The one with which ye have been made free, so the clause specifies it. |
| alma 2:21 | plots whereby | **describes** | describes: 'Their plots' are already specific; the clause adds purpose, 'by which he might guard himself'. | describes: Their plans and plots are already fixed, and the clause adds the purpose they served for the enemy. The 'whereby he might guard' clause is loose and adverbial. |
| alma 34:33 | darkness wherein | **split** | identifies: 'The night of darkness wherein no labor can be performed' defines which night/darkness is meant, the end-of-life one. | describes: 'The night of darkness' is already a specific, fixed time, and the clause adds that no labor can be done in it. |
| alma 61:21 | liberty wherewith | **split** | describes: 'That liberty' is a known specific liberty and the clause adds how God made them free. | identifies: Which liberty? The one with which God hath made them free, so the clause specifies it. |
| helaman 5:12 | foundation whereon | **describes** | describes: The foundation was already specified as the rock of the Redeemer; the clause adds 'on which if men build they cannot fall'. | describes: 'A sure foundation' is already determined, and the clause adds a further fact about it, that men who build on it can not fall. |
| helaman 8:12 | power whereby | **identifies** | identifies: 'No power whereby I may know' names the kind of power being denied, defined by the clause. | identifies: What power is meant? The power by which I may know the judgments, so the clause says which power is denied. |
| 3nephi 12:30 | things wherein | **split** | identifies: 'These things wherein ye will take up your cross' picks out which things (those that involve the cross) to deny. | describes: 'These things' is already fixed by 'these', and the clause adds that in them ye will take up your cross. |
| 3nephi 21:27 | way whereby | **identifies** | identifies: 'The way whereby they may come unto me' defines which way is prepared. | identifies: Which way? The one by which they may come unto me, so the clause defines it. |
| 3nephi 21:28 | way whereby | **identifies** | identifies: 'The way whereby his people may be gathered home' defines which way. | identifies: Which way? The one by which his people may be gathered home, so the clause defines it. |
| 3nephi 27:3 | name whereby | **identifies** | identifies: 'The name whereby we shall call this church' defines which name they ask for. | identifies: Which name? The one by which we shall call this church, so the clause fixes the name asked for. |
| 3nephi 28:2 | ministry wherein | **describes** | describes: 'Our ministry' is already specific; the clause adds 'in which thou hast called us'. | describes: 'Our ministry' is already fixed by 'our', and the clause adds the fact that thou hast called us in it. |
| ether 8:8 | plan whereby | **identifies** | identifies: 'A plan whereby she could redeem the kingdom' is an indefinite noun defined by the clause. | identifies: What plan? One by which she could redeem the kingdom, so the clause says what kind of plan. |

## The settled verses' read-aloud lines (SEAM_WHERE_REL on, the merged verdicts read)

Identifies: the relative is barred from its head (l.80), so the line joins. Describes: a licensed seam, scored. The split and other-head verses, and 1 Ne 5:8 (pinned), keep their published lines (m41, m92) and are not shown. **Proposed hold:** Mosiah 7:10 - the join moves the forced split to "so bold as to come / near the walls of the city" (the FORCED_SPLIT_RANK_FIRST class, w102). Describes verses that do not change keep their published break: Mosiah 3:24, Mosiah 5:4, Alma 2:21, Hel 5:12.

## 1nephi 5:20

before:

    And it came to pass that thus far I and my father had kept the commandments
    wherewith the Lord had commanded us.

after:

    And it came to pass that thus far I and my father had kept the commandments wherewith the Lord had commanded us.

## 1nephi 17:3

before:

    And thus we see that the commandments of God must be fulfilled.
    And if it so be that the children of men keep the commandments of God he doth nourish them,
    and strengthen them,
    and provide means
    whereby they can accomplish the thing which he has commanded them;
    wherefore, he did provide means for us
    while we did sojourn in the wilderness.

after:

    And thus we see that the commandments of God must be fulfilled.
    And if it so be that the children of men keep the commandments of God he doth nourish them,
    and strengthen them,
    and provide means whereby they can accomplish the thing which he has commanded them;
    wherefore, he did provide means for us
    while we did sojourn in the wilderness.

## mosiah 2:27

before:

    Therefore, as I said unto you that I had served you,
    walking with a clear conscience before God,
    even so I at this time have caused that ye should assemble yourselves together,
    that I might be found blameless,
    and that your blood should not come upon me,
    when I shall stand to be judged of God of the things
    whereof he hath commanded me concerning you.

after:

    Therefore, as I said unto you that I had served you,
    walking with a clear conscience before God,
    even so I at this time have caused that ye should assemble yourselves together,
    that I might be found blameless,
    and that your blood should not come upon me,
    when I shall stand to be judged of God of the things whereof he hath commanded me concerning you.

## mosiah 7:10

before:

    And now, I desire to know the cause
    whereby ye were so bold as to come near the walls of the city, when I, myself, was with my guards without the gate?

after:

    And now, I desire to know the cause whereby ye were so bold as to come
    near the walls of the city, when I, myself, was with my guards without the gate?

## helaman 8:12

before:

    And now behold, if God gave unto this man such power,
    then why should ye dispute among yourselves,
    and say that he hath given unto me no power
    whereby I may know concerning the judgments that shall come upon you
    except ye repent?

after:

    And now behold, if God gave unto this man such power,
    then why should ye dispute among yourselves,
    and say that he hath given unto me no power whereby I may know concerning the judgments that shall come upon you
    except ye repent?

## 3nephi 21:27

before:

    Yea, the work shall commence among all the dispersed of my people, with the Father
    to prepare the way
    whereby they may come unto me, that they may call on the Father in my name.

after:

    Yea, the work shall commence among all the dispersed of my people, with the Father
    to prepare the way whereby they may come unto me,
    that they may call on the Father in my name.

## 3nephi 21:28

before:

    Yea, and then shall the work commence, with the Father among all nations
    in preparing the way
    whereby his people may be gathered home to the land of their inheritance.

after:

    Yea, and then shall the work commence, with the Father among all nations
    in preparing the way whereby his people may be gathered home to the land of their inheritance.

## 3nephi 27:3

before:

    And they said unto him:
    Lord, we will that thou wouldst tell us the name
    whereby we shall call this church;
    for there are disputations among the people concerning this matter.

after:

    And they said unto him:
    Lord, we will that thou wouldst tell us the name whereby we shall call this church;
    for there are disputations among the people concerning this matter.

## 3nephi 28:2

before:

    And they all spake,
    save it were three, saying:
    We desire that after we have lived unto the age of man,
    that our ministry,
    wherein thou hast called us, may have an end,
    that we may speedily come unto thee in thy kingdom.

after:

    And they all spake,
    save it were three, saying:
    We desire that after we have lived unto the age of man,
    that our ministry, wherein thou hast called us, may have an end,
    that we may speedily come unto thee in thy kingdom.

## ether 8:8

before:

    Now the daughter of Jared being exceedingly expert, and seeing the sorrows of her father, thought to devise a plan
    whereby she could redeem the kingdom unto her father.

after:

    Now the daughter of Jared being exceedingly expert, and seeing the sorrows of her father, thought to devise a plan whereby she could redeem the kingdom unto her father.

