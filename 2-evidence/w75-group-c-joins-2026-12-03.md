# Per-join triage: ep1, newref against flag off

Written by `5-machinery/scripts/join_triage.py` (calibrated: mosiah 18:32 S-a clause=True; mosiah 9:2 S-b clause=False; 1nephi 10:4 S-d clause=True).
One row per break the flag run removes. Our lines only; Skousen's lines are in the private copy.

- **seam class:** the engine's class for the removed break (`none`: no licensed seam there).
- **clause boundary:** S-a, or a finite clause on each side of the old break (a predicate with its own subject, its verb no -ing form). Read structurally, since the live parse has no morphological features. It also flags a relative clause inside the joined line, so it over-flags rather than misses.
- **> span:** past the band's span (oral 6, silent 13 words; atu-method framework.md:138, :143). Every oral join passes 6.
- **Skousen:** toward means Skousen has no break there either. **overridden:** the verse is in overrides.json or final-pins.json, and is left out of the excluded count.

| part | band | joins | verses | S-a joins | clause-boundary joins | over span | over 25 | Skousen raw toward / away | excluded toward / away |
|---|---|---|---|---|---|---|---|---|---|
| ep1 | oral | 5 | 5 | 0 | 1 | 5 | 0 | 4 / 1 | 4 / 1 |
| ep1 | silent | 5 | 5 | 0 | 1 | 4 | 0 | 4 / 1 | 4 / 1 |
| newref | oral | 153 | 144 | 4 | 49 | 153 | 1 | 117 / 36 | 111 / 35 |
| newref | silent | 114 | 111 | 39 | 64 | 107 | 1 | 63 / 51 | 60 / 50 |

| part | band | verse | seam class | clause boundary | words | > span | > 25 | Skousen | overridden | joined line (ours) |
|---|---|---|---|---|---|---|---|---|---|---|
| ep1 | oral | 1nephi 7:12 | S-h | no | 9 | yes | no | toward | no | according to his will, for the children of men, |
| ep1 | oral | 2nephi 25:6 | S-h | yes | 24 | yes | no | away | no | and I have made mention unto my children concerning the judgments of God, which hath come to pass among the Jews, unto my children, |
| ep1 | oral | alma 6:8 | S-h | no | 19 | yes | no | toward | no | and began to declare the word of God unto the church which was established in the valley of Gideon, |
| ep1 | oral | alma 61:15 | S-h | no | 14 | yes | no | toward | no | give unto them power to conduct the war in that part of the land, |
| ep1 | oral | 3nephi 28:7 | S-h | no | 19 | yes | no | toward | no | according to the will of the Father, when I shall come in my glory with the powers of heaven. |
| ep1 | silent | 1nephi 7:12 | S-h | no | 9 | no | no | toward | no | according to his will, for the children of men, |
| ep1 | silent | 2nephi 25:6 | S-h | yes | 24 | yes | no | away | no | and I have made mention unto my children concerning the judgments of God, which hath come to pass among the Jews, unto my children, |
| ep1 | silent | alma 6:8 | S-h | no | 19 | yes | no | toward | no | and began to declare the word of God unto the church which was established in the valley of Gideon, |
| ep1 | silent | alma 61:15 | S-h | no | 14 | yes | no | toward | no | give unto them power to conduct the war in that part of the land, |
| ep1 | silent | 3nephi 28:7 | S-h | no | 19 | yes | no | toward | no | according to the will of the Father, when I shall come in my glory with the powers of heaven. |
| newref | oral | 1nephi 4:31 | S-f | no | 10 | yes | no | toward | no | And now I, Nephi, being a man large in stature, |
| newref | oral | 1nephi 5:14 | S-c | no | 12 | yes | no | toward | no | also found upon the plates of brass a genealogy of his fathers; |
| newref | oral | 1nephi 8:20 | S-b | yes | 17 | yes | no | toward | no | And I also beheld a strait and narrow path, which came along by the rod of iron, |
| newref | oral | 1nephi 8:20 | S-h | no | 16 | yes | no | toward | no | and it also led by the head of the fountain, unto a large and spacious field, |
| newref | oral | 1nephi 9:1 | S-h | no | 18 | yes | no | toward | no | And all these things did my father see, and hear, and speak, as he dwelt in a tent, |
| newref | oral | 1nephi 9:5 | S-h | no | 16 | yes | no | away | no | Wherefore, the Lord hath commanded me to make these plates for a wise purpose in him, |
| newref | oral | 1nephi 10:4 | S-d | yes | 24 | yes | no | away | no | Yea, even six hundred years from the time that my father left Jerusalem, a prophet would the Lord God raise up among the Jews-- |
| newref | oral | 1nephi 16:6 | S-h | yes | 14 | yes | no | toward | no | as my father dwelt in a tent in the valley which he called Lemuel. |
| newref | oral | 1nephi 16:23 | S-h | no | 17 | yes | no | toward | no | wherefore, I did arm myself with a bow and an arrow, with a sling and with stones. |
| newref | oral | 1nephi 18:18 | S-h | no | 14 | yes | no | toward | no | yea, even they were near to be cast with sorrow into a watery grave. |
| newref | oral | 2nephi 1:1 | S-f | yes | 18 | yes | no | toward | no | And now it came to pass that after I, Nephi, had made an end of teaching my brethren, |
| newref | oral | 2nephi 5:16 | S-f | no | 7 | yes | no | toward | no | And I, Nephi, did build a temple; |
| newref | oral | 2nephi 5:24 | S-d | yes | 20 | yes | no | away | no | And because of their cursing which was upon them they did become an idle people, full of mischief and subtlety, |
| newref | oral | 2nephi 8:4 | S-h | no | 14 | yes | no | toward | no | and I will make my judgment to rest for a light for the people. |
| newref | oral | 2nephi 9:9 | S-h | no | 18 | yes | no | toward | no | yea, to that being who beguiled our first parents, who transformeth himself nigh unto an angel of light, |
| newref | oral | 2nephi 9:33 | S-d | no | 19 | yes | no | away | no | Wo unto the uncircumcised of heart, for a knowledge of their iniquities shall smite them at the last day. |
| newref | oral | 2nephi 9:47 | S-h | no | 15 | yes | no | toward | no | is it expedient that I should awake you to an awful reality of these things? |
| newref | oral | 2nephi 10:18 | S-h | no | 19 | yes | no | toward | no | nevertheless, I will soften the hearts of the Gentiles, that they shall be like unto a father to them; |
| newref | oral | 2nephi 13:24 | S-c | no | 9 | yes | no | toward | yes | and instead of a stomacher, a girding of sackcloth; |
| newref | oral | 2nephi 17:20 | S-h | yes | 22 | yes | no | toward | no | shall the Lord shave with a razor that is hired, by them beyond the river, by the king of Assyria, the head, |
| newref | oral | 2nephi 18:1 | S-h | no | 10 | yes | no | toward | no | and write in it with a man's pen, concerning Maher-shalal-hash-baz. |
| newref | oral | 2nephi 21:10 | S-d | no | 20 | yes | no | toward | no | And in that day there shall be a root of Jesse, which shall stand for an ensign of the people; |
| newref | oral | 2nephi 21:10 | S-h | no | 20 | yes | no | toward | no | And in that day there shall be a root of Jesse, which shall stand for an ensign of the people; |
| newref | oral | 2nephi 25:28 | S-f | no | 10 | yes | no | toward | no | And now behold, my people, ye are a stiffnecked people; |
| newref | oral | 2nephi 25:28 | S-h | no | 14 | yes | no | toward | no | And the words which I have spoken shall stand as a testimony against you; |
| newref | oral | 2nephi 27:2 | S-b | no | 25 | yes | no | toward | no | they shall be visited of the Lord of Hosts, with thunder and with earthquake, and with a great noise, and with storm, and with tempest, |
| newref | oral | 2nephi 29:2 | S-h | yes | 25 | yes | no | away | no | and my words shall hiss forth unto the ends of the earth, for a standard unto my people, which are of the house of Israel; |
| newref | oral | 2nephi 30:18 | S-h | no | 19 | yes | no | away | no | and Satan shall have power over the hearts of the children of men no more, for a long time. |
| newref | oral | jacob 4:1 | S-h | no | 20 | yes | no | toward | no | (and I cannot write but a little of my words, because of the difficulty of engraving our words upon plates) |
| newref | oral | jacob 4:12 | S-h | no | 17 | yes | no | toward | no | for why not speak of the atonement of Christ, and attain to a perfect knowledge of him, |
| newref | oral | jacob 5:2 | S-c | no | 11 | yes | no | toward | no | and hear the words of me, a prophet of the Lord. |
| newref | oral | jacob 5:3 | S-h | yes | 18 | yes | no | toward | no | I will liken thee, O house of Israel, like unto a tame olive tree, which a man took |
| newref | oral | jacob 5:76 | S-h | yes | 23 | yes | no | toward | no | wherefore I will lay up unto mine own self of the fruit, for a long time, according to that which I have spoken. |
| newref | oral | enos 1:20 | S-b | no | 23 | yes | no | away | yes | and they were led by their evil nature that they became wild, and ferocious, and a blood-thirsty people, full of idolatry and filthiness; |
| newref | oral | omni 1:26 | S-h | no | 16 | yes | no | toward | no | and offer your whole souls as an offering unto him, and continue in fasting and praying, |
| newref | oral | omni 1:28 | S-b | no | 13 | yes | no | toward | no | And their leader being a strong and mighty man, and a stiffnecked man, |
| newref | oral | omni 1:30 | S-f | no | 11 | yes | no | toward | no | And I, Amaleki, had a brother, who also went with them; |
| newref | oral | mosiah 2:38 | S-h | no | 18 | yes | no | away | no | the demands of divine justice do awaken his immortal soul to a lively sense of his own guilt, |
| newref | oral | mosiah 2:40 | S-h | yes | 20 | yes | no | toward | no | I pray that ye should awake to a remembrance of the awful situation of those that have fallen into transgression. |
| newref | oral | mosiah 2:41 | S-h | no | 18 | yes | no | toward | no | they are received into heaven, that thereby they may dwell with God in a state of never-ending happiness. |
| newref | oral | mosiah 3:24 | S-h | no | 14 | yes | no | toward | no | They shall stand as a bright testimony against this people, at the judgment day; |
| newref | oral | mosiah 3:25 | S-h | no | 17 | yes | no | away | no | which doth cause them to shrink from the presence of the Lord into a state of misery |
| newref | oral | mosiah 4:5 | S-h | no | 22 | yes | no | away | no | For behold, if the knowledge of the goodness of God at this time has awakened you to a sense of your nothingness, |
| newref | oral | mosiah 4:20 | S-h | no | 21 | yes | no | toward | no | And behold, even at this time, ye have been calling on his name, and begging for a remission of your sins. |
| newref | oral | mosiah 8:8 | S-h | yes | 20 | yes | no | toward | no | having discovered a land which had been peopled with a people who were as numerous as the hosts of Israel. |
| newref | oral | mosiah 9:2 | S-b | no | 9 | yes | no | toward | no | but he being an austere and a blood-thirsty man |
| newref | oral | mosiah 13:10 | S-d | yes | 16 | yes | no | away | no | after this, shall be as a type and a shadow of things which are to come. |
| newref | oral | mosiah 14:3 | S-c | no | 11 | yes | no | away | no | He is despised and rejected of men; a man of sorrows, |
| newref | oral | mosiah 17:10 | S-h | no | 14 | yes | no | toward | no | and this shall also stand as a testimony against you at the last day. |
| newref | oral | mosiah 18:32 | S-a | yes | 16 | yes | no | toward | no | But behold, it came to pass that the king, having discovered a movement among the people, |
| newref | oral | mosiah 21:35 | S-h | yes | 23 | yes | no | toward | no | They were desirous to be baptized as a witness and a testimony that they were willing to serve God with all their hearts; |
| newref | oral | mosiah 23:4 | S-c | no | 13 | yes | no | away | no | yea, even a very beautiful and pleasant land, a land of pure water. |
| newref | oral | mosiah 23:31 | S-h | yes | 17 | yes | no | away | no | And behold, they had found those priests of king Noah, in a place which they called Amulon; |
| newref | oral | mosiah 24:19 | S-d | no | 15 | yes | no | toward | no | And in the morning the Lord caused a deep sleep to come upon the Lamanites, |
| newref | oral | mosiah 27:28 | S-h | no | 15 | yes | no | toward | no | the Lord in mercy hath seen fit to snatch me out of an everlasting burning, |
| newref | oral | mosiah 29:40 | S-h | no | 15 | yes | no | toward | no | for they did not look upon him as a tyrant who was seeking for gain, |
| newref | oral | alma 3:22 | S-a | yes | 20 | yes | no | toward | no | Now Alma himself being afflicted with a wound did not go up to battle at this time against the Lamanites; |
| newref | oral | alma 3:22 | S-d | no | 20 | yes | no | away | no | Now Alma himself being afflicted with a wound did not go up to battle at this time against the Lamanites; |
| newref | oral | alma 3:26 | S-b | no | 10 | yes | no | toward | no | whether it be a good spirit or a bad one. |
| newref | oral | alma 5:12 | S-d | no | 14 | yes | no | toward | no | And according to his faith there was a mighty change wrought in his heart. |
| newref | oral | alma 5:19 | S-h | no | 20 | yes | no | away | no | I say unto you, can ye look up to God at that day with a pure heart and clean hands? |
| newref | oral | alma 7:6 | S-h | yes | 19 | yes | no | away | no | and that ye look forward for the remission of your sins, with an everlasting faith, which is to come. |
| newref | oral | alma 11:45 | S-h | yes | 25 | yes | no | toward | yes | I say unto you that this mortal body is raised to an immortal body, that is from death, even from the first death unto life, |
| newref | oral | alma 12:16 | S-h | no | 21 | yes | no | toward | no | then is a time that whosoever dieth in his sins, as to a temporal death, shall also die a spiritual death; |
| newref | oral | alma 14:6 | S-h | no | 15 | yes | no | toward | no | and his soul began to be harrowed up under a consciousness of his own guilt; |
| newref | oral | alma 14:29 | S-a | yes | 8 | yes | no | toward | no | Now the people having heard a great noise |
| newref | oral | alma 15:3 | S-h | yes | 14 | yes | no | toward | no | And also Zeezrom lay sick at Sidom, with a burning fever, which was caused |
| newref | oral | alma 15:15 | S-d | yes | 21 | yes | no | away | no | But as to the people that were in the land of Ammonihah, they yet remained a hard-hearted and a stiffnecked people; |
| newref | oral | alma 17:39 | S-h | yes | 18 | yes | no | away | no | and they were carried in unto the king for a testimony of the things which they had done. |
| newref | oral | alma 19:16 | S-h | no | 19 | yes | no | away | no | she having been converted unto the Lord for many years, on account of a remarkable vision of her father-- |
| newref | oral | alma 22:27 | S-h | yes | 25 | yes | no | away | no | and on the west, and which was divided from the land of Zarahemla by a narrow strip of wilderness, which ran from the sea east |
| newref | oral | alma 24:16 | S-h | yes | 19 | yes | no | away | no | that they may be kept bright, as a testimony that we have never used them, at the last day; |
| newref | oral | alma 25:10 | S-d | yes | 14 | yes | no | toward | no | What ye shall do unto me shall be a type of things to come. |
| newref | oral | alma 26:36 | S-h | no | 7 | yes | no | toward | no | from its body in a strange land; |
| newref | oral | alma 26:36 | S-h | no | 21 | yes | no | toward | no | yea, I say, blessed be the name of my God, who has been mindful of us, wanderers in a strange land. |
| newref | oral | alma 28:6 | S-b | no | 13 | yes | no | toward | no | yea, a time of solemnity, and a time of much fasting and prayer. |
| newref | oral | alma 30:13 | S-h | yes | 22 | yes | no | toward | no | O ye that are bound down under a foolish and a vain hope, why do ye yoke yourselves with such foolish things? |
| newref | oral | alma 30:41 | S-h | yes | 14 | yes | no | toward | no | But, behold, I have all things as a testimony that these things are true; |
| newref | oral | alma 31:3 | S-h | yes | 14 | yes | no | toward | no | Now the Zoramites had gathered themselves together in a land which they called Antionum, |
| newref | oral | alma 31:12 | S-h | yes | 15 | yes | no | toward | no | and they did worship after a manner which Alma and his brethren had never beheld; |
| newref | oral | alma 31:17 | S-h | no | 24 | yes | no | toward | no | that we may not be led away after the foolish traditions of our brethren, which doth bind them down to a belief of Christ, |
| newref | oral | alma 31:18 | S-b | no | 11 | yes | no | toward | no | O God, that we are a chosen and a holy people. |
| newref | oral | alma 32:28 | S-b | no | 11 | yes | no | toward | yes | behold, if it be a true seed, or a good seed, |
| newref | oral | alma 32:29 | S-h | no | 15 | yes | no | toward | no | I say unto you, Yea; nevertheless it hath not grown up to a perfect knowledge. |
| newref | oral | alma 34:12 | S-h | yes | 21 | yes | no | toward | no | therefore there can be nothing which is short of an infinite atonement which will suffice for the sins of the world. |
| newref | oral | alma 37:12 | S-h | yes | 17 | yes | no | toward | no | if I only say they are preserved for a wise purpose, which purpose is known unto God; |
| newref | oral | alma 37:14 | S-h | yes | 24 | yes | no | toward | yes | and also which he will keep and preserve for a wise purpose in him, that he may show forth his power unto future generations. |
| newref | oral | alma 37:44 | S-h | no | 22 | yes | no | toward | no | For behold, it is as easy to give heed to the word of Christ, which will point to you a straight course |
| newref | oral | alma 37:44 | S-h | no | 24 | yes | no | toward | no | as it was for our fathers to give heed to this compass, which would point unto them a straight course to the promised land. |
| newref | oral | alma 37:45 | S-h | no | 24 | yes | no | toward | no | shall the words of Christ, if we follow their course, carry us beyond this vale of sorrow into a far better land of promise. |
| newref | oral | alma 39:8 | S-h | no | 16 | yes | no | toward | no | and except ye repent they will stand as a testimony against you at the last day. |
| newref | oral | alma 42:1 | S-h | no | 21 | yes | no | toward | no | for ye do try to suppose that it is injustice that the sinner should be consigned to a state of misery. |
| newref | oral | alma 42:9 | S-d | no | 16 | yes | no | toward | no | and the fall had brought upon all mankind a spiritual death as well as a temporal, |
| newref | oral | alma 43:35 | S-h | yes | 21 | yes | no | toward | no | the army which was concealed on the south of the hill, which was led by a man whose name was Lehi, |
| newref | oral | alma 46:3 | S-d | yes | 18 | yes | no | away | no | Now the leader of those who were wroth against their brethren was a large and a strong man; |
| newref | oral | alma 47:6 | S-h | no | 20 | yes | no | toward | no | being fixed in their minds with a determined resolution that they would not be subjected to go against the Nephites. |
| newref | oral | alma 49:8 | S-h | yes | 24 | yes | no | toward | no | But behold, to their uttermost astonishment, they were prepared for them, in a manner which never had been known among the children of Lehi. |
| newref | oral | alma 50:8 | S-h | no | 18 | yes | no | toward | no | And the land of Nephi did run in a straight course from the east sea to the west. |
| newref | oral | alma 52:8 | S-h | yes | 20 | yes | no | away | no | that he should retain all the prisoners of the Lamanites as a ransom for those whom the Lamanites had taken. |
| newref | oral | alma 52:21 | S-h | yes | 16 | yes | no | toward | no | therefore, he resolved upon a plan that he might decoy the Lamanites out of their strongholds. |
| newref | oral | alma 53:4 | S-h | no | 22 | yes | no | away | no | until they had encircled the city of Bountiful round about with a strong wall of timbers and earth, to an exceeding height. |
| newref | oral | alma 54:3 | S-h | yes | 21 | yes | no | toward | no | therefore Moroni resolved upon a stratagem to obtain as many prisoners of the Nephites from the Lamanites as it were possible. |
| newref | oral | alma 56:30 | S-h | no | 16 | yes | no | toward | no | therefore Antipus ordered that I should march forth with my little sons to a neighboring city, |
| newref | oral | alma 57:16 | S-d | no | 19 | yes | no | away | no | And now, in those critical circumstances, it became a very serious matter to determine concerning these prisoners of war; |
| newref | oral | alma 58:8 | S-h | no | 25 | yes | no | toward | no | But it came to pass that we did receive food, which was guarded to us by an army of two thousand men to our assistance; |
| newref | oral | alma 60:7 | S-h | no | 14 | yes | no | toward | no | Can you think to sit upon your thrones in a state of thoughtless stupor, |
| newref | oral | alma 62:14 | S-h | no | 14 | yes | no | toward | no | took their march with a large body of men towards the land of Nephihah, |
| newref | oral | helaman 1:12 | S-h | yes | 16 | yes | no | away | no | did mingle themselves among the people, in a manner that they all could not be found; |
| newref | oral | helaman 1:16 | S-c | no | 23 | yes | no | away | no | Therefore, the king of the Lamanites, whose name was Tubaloth, who was the son of Ammoron, supposing that Coriantumr, being a mighty man, |
| newref | oral | helaman 2:11 | S-h | no | 16 | yes | no | toward | no | And they took their flight out of the land, by a secret way, into the wilderness; |
| newref | oral | helaman 3:22 | S-h | no | 17 | yes | no | away | no | And it came to pass that the wars and contentions began to cease, in a small degree, |
| newref | oral | helaman 5:24 | S-d/S-h | no | 14 | yes | no | toward | no | And when they saw that they were encircled about with a pillar of fire, |
| newref | oral | helaman 6:15 | S-h | no | 26 | yes | yes | toward | no | And it came to pass that in the sixty and sixth year of the reign of the judges, behold, Cezoram was murdered by an unknown hand |
| newref | oral | helaman 11:18 | S-h | no | 24 | yes | no | toward | no | but they did esteem him as a great prophet, and a man of God, having great power and authority given unto him from God. |
| newref | oral | helaman 11:26 | S-d | no | 17 | yes | no | away | no | yea, even in the space of not many years, they became an exceedingly great band of robbers; |
| newref | oral | helaman 13:2 | S-c | yes | 15 | yes | no | toward | no | And it came to pass that in this year there was one Samuel, a Lamanite, |
| newref | oral | 3nephi 1:28 | S-h | no | 20 | yes | no | toward | no | And it came to pass that in the ninety and fourth year they began to increase in a great degree, |
| newref | oral | 3nephi 3:12 | S-f | no | 10 | yes | no | toward | no | Now behold, this Lachoneus, the governor, was a just man, |
| newref | oral | 3nephi 6:16 | S-b | no | 9 | yes | no | toward | no | therefore they had enjoyed peace but a few years. |
| newref | oral | 3nephi 9:20 | S-b | no | 7 | yes | no | toward | no | a broken heart and a contrite spirit. |
| newref | oral | 3nephi 9:20 | S-b | no | 13 | yes | no | toward | no | And whoso cometh unto me with a broken heart and a contrite spirit, |
| newref | oral | 3nephi 11:37 | S-h | no | 15 | yes | no | toward | no | And again I say unto you, ye must repent, and become as a little child, |
| newref | oral | 3nephi 12:19 | S-b | no | 12 | yes | no | toward | no | and come unto me with a broken heart and a contrite spirit. |
| newref | oral | 3nephi 12:38 | S-b | no | 11 | yes | no | toward | no | an eye for an eye, and a tooth for a tooth; |
| newref | oral | 3nephi 14:24 | S-h | yes | 15 | yes | no | toward | yes | I will liken him unto a wise man, who built his house upon a rock-- |
| newref | oral | 3nephi 19:19 | S-a/S-b | yes | 22 | yes | no | away | no | And it came to pass that Jesus departed out of the midst of them, and went a little way off from them |
| newref | oral | 3nephi 19:27 | S-b | no | 12 | yes | no | toward | no | And he turned from them again, and went a little way off |
| newref | oral | 3nephi 21:4 | S-h | no | 14 | yes | no | toward | no | that these things might come forth from them unto a remnant of your seed, |
| newref | oral | 3nephi 26:12 | S-f | no | 10 | yes | no | toward | no | And now I, Mormon, make an end of my sayings, |
| newref | oral | 3nephi 28:15 | S-h | no | 15 | yes | no | toward | no | they could not tell; for it did seem unto them like a transfiguration of them, |
| newref | oral | 3nephi 28:22 | S-h | no | 15 | yes | no | away | no | and behold they did play with the beasts as a child with a suckling lamb, |
| newref | oral | 3nephi 28:32 | S-d | no | 20 | yes | no | toward | no | Yea even among the Gentiles shall there be a great and marvelous work wrought by them, before that judgment day. |
| newref | oral | mormon 2:9 | S-h | yes | 23 | yes | no | toward | no | and he came against us with an army of forty and four thousand. And behold, I withstood him with forty and two thousand. |
| newref | oral | mormon 2:9 | S-h | no | 23 | yes | no | toward | no | and he came against us with an army of forty and four thousand. And behold, I withstood him with forty and two thousand. |
| newref | oral | mormon 2:18 | S-d | no | 18 | yes | no | toward | no | And upon the plates of Nephi I did make a full account of all the wickedness and abominations; |
| newref | oral | mormon 2:25 | S-h | no | 21 | yes | no | toward | no | And it came to pass that we did contend with an army of thirty thousand against an army of fifty thousand. |
| newref | oral | mormon 2:28 | S-d | no | 15 | yes | no | away | no | And in the three hundred and fiftieth year we made a treaty with the Lamanites |
| newref | oral | mormon 3:16 | S-h | yes | 18 | yes | no | toward | no | and I did stand as an idle witness to manifest unto the world the things which I saw |
| newref | oral | mormon 6:2 | S-f | no | 12 | yes | no | toward | no | And I, Mormon, wrote an epistle unto the king of the Lamanites, |
| newref | oral | mormon 6:2 | S-h | yes | 12 | yes | no | away | no | unto the land of Cumorah, by a hill which was called Cumorah, |
| newref | oral | mormon 8:15 | S-h | no | 15 | yes | no | toward | no | for God wills that it shall be done with an eye single to his glory, |
| newref | oral | mormon 9:3 | S-h | no | 15 | yes | no | away | no | Do ye suppose that ye shall dwell with him under a consciousness of your guilt? |
| newref | oral | mormon 9:10 | S-d | yes | 14 | yes | no | toward | no | And now, if ye have imagined up unto yourselves a god who doth vary, |
| newref | oral | mormon 9:15 | S-d | yes | 23 | yes | no | away | no | And now, O all ye that have imagined up unto yourselves a god who can do no miracles, I would ask of you, |
| newref | oral | ether 1:42 | S-h | yes | 19 | yes | no | toward | no | and I will go before thee into a land which is choice above all the lands of the earth. |
| newref | oral | ether 2:7 | S-h | no | 23 | yes | no | toward | no | even unto the land of promise, which was choice above all other lands, which the Lord God had preserved for a righteous people. |
| newref | oral | ether 5:4 | S-h | no | 15 | yes | no | toward | yes | and all this shall stand as a testimony against the world at the last day. |
| newref | oral | ether 9:3 | S-h | yes | 16 | yes | no | toward | no | And the Lord warned Omer in a dream that he should depart out of the land; |
| newref | oral | ether 9:24 | S-b | no | 17 | yes | no | toward | no | And it came to pass that Coriantum took to wife, in his old age, a young maid, |
| newref | oral | ether 12:19 | S-h | no | 17 | yes | no | toward | no | but truly saw with their eyes the things which they had beheld with an eye of faith, |
| newref | oral | ether 13:9 | S-b | no | 11 | yes | no | toward | no | And there shall be a new heaven and a new earth; |
| newref | oral | moroni 6:2 | S-b | no | 12 | yes | no | toward | no | save they came forth with a broken heart and a contrite spirit, |
| newref | oral | moroni 8:21 | S-b | no | 15 | yes | no | toward | no | Wo unto such, for they are in danger of death, hell, and an endless torment. |
| newref | silent | 1nephi 1:6 | S-a | yes | 24 | yes | no | away | no | And it came to pass as he prayed unto the Lord, there came a pillar of fire and dwelt upon a rock before him; |
| newref | silent | 1nephi 2:7 | S-b | no | 19 | yes | no | away | no | And it came to pass that he built an altar of stones, and made an offering unto the Lord, |
| newref | silent | 1nephi 4:7 | S-a | yes | 14 | yes | no | toward | no | and as I came near unto the house of Laban I beheld a man, |
| newref | silent | 1nephi 8:4 | S-c | no | 19 | yes | no | toward | no | I fear exceedingly because of you; for behold, methought I saw in my dream, a dark and dreary wilderness. |
| newref | silent | 1nephi 8:9 | S-a | yes | 19 | yes | no | away | no | And it came to pass after I had prayed unto the Lord I beheld a large and spacious field. |
| newref | silent | 1nephi 8:26 | S-c | no | 16 | yes | no | toward | no | and beheld, on the other side of the river of water, a great and spacious building; |
| newref | silent | 1nephi 9:1 | S-h | no | 18 | yes | no | toward | no | And all these things did my father see, and hear, and speak, as he dwelt in a tent, |
| newref | silent | 1nephi 10:4 | S-d | yes | 24 | yes | no | away | no | Yea, even six hundred years from the time that my father left Jerusalem, a prophet would the Lord God raise up among the Jews-- |
| newref | silent | 1nephi 15:16 | S-a | yes | 18 | yes | no | away | no | they shall be grafted in, being a natural branch of the olive tree, into the true olive tree. |
| newref | silent | 1nephi 17:41 | S-a | yes | 14 | yes | no | away | no | and after they were bitten he prepared a way that they might be healed; |
| newref | silent | 1nephi 19:10 | S-f | no | 16 | yes | no | away | no | according to the words of the angel, as a man, into the hands of wicked men, |
| newref | silent | 2nephi 5:24 | S-d | yes | 20 | yes | no | away | no | And because of their cursing which was upon them they did become an idle people, full of mischief and subtlety, |
| newref | silent | 2nephi 13:7 | S-a | yes | 18 | yes | no | away | no | for in my house there is neither bread nor clothing; make me not a ruler of the people. |
| newref | silent | 2nephi 17:20 | S-h | yes | 22 | yes | no | toward | no | shall the Lord shave with a razor that is hired, by them beyond the river, by the king of Assyria, the head, |
| newref | silent | 2nephi 20:22 | S-a/S-d | yes | 19 | yes | no | away | no | For though thy people Israel be as the sand of the sea, yet a remnant of them shall return; |
| newref | silent | 2nephi 21:10 | S-d | no | 20 | yes | no | toward | no | And in that day there shall be a root of Jesse, which shall stand for an ensign of the people; |
| newref | silent | 2nephi 27:2 | S-b | no | 25 | yes | no | toward | no | they shall be visited of the Lord of Hosts, with thunder and with earthquake, and with a great noise, and with storm, and with tempest, |
| newref | silent | 2nephi 28:8 | S-b | no | 19 | yes | no | away | no | yea, lie a little, take the advantage of one because of his words, dig a pit for thy neighbor; |
| newref | silent | 2nephi 29:2 | S-h | yes | 25 | yes | no | away | no | and my words shall hiss forth unto the ends of the earth, for a standard unto my people, which are of the house of Israel; |
| newref | silent | jacob 4:1 | S-h | no | 20 | yes | no | toward | no | (and I cannot write but a little of my words, because of the difficulty of engraving our words upon plates) |
| newref | silent | jacob 4:2 | S-c | no | 16 | yes | no | away | no | and also our beloved brethren, a small degree of knowledge concerning us, or concerning their fathers-- |
| newref | silent | jacob 5:76 | S-h | yes | 23 | yes | no | toward | no | wherefore I will lay up unto mine own self of the fruit, for a long time, according to that which I have spoken. |
| newref | silent | jacob 6:8 | S-b | no | 19 | yes | no | away | no | and deny the good word of Christ, and the power of God, and the gift of the Holy Ghost, |
| newref | silent | jacob 7:1 | S-a | yes | 25 | yes | no | away | no | And now it came to pass after some years had passed away, there came a man among the people of Nephi, whose name was Sherem. |
| newref | silent | jacob 7:26 | S-b | no | 19 | yes | no | toward | no | we being a lonesome and a solemn people, wanderers, cast out from Jerusalem, born in tribulation, in a wilderness, |
| newref | silent | enos 1:20 | S-b | no | 23 | yes | no | away | yes | and they were led by their evil nature that they became wild, and ferocious, and a blood-thirsty people, full of idolatry and filthiness; |
| newref | silent | mosiah 2:27 | S-a | yes | 18 | yes | no | toward | no | Therefore, as I said unto you that I had served you, walking with a clear conscience before God, |
| newref | silent | mosiah 2:38 | S-b | no | 14 | yes | no | toward | no | Therefore if that man repenteth not, and remaineth and dieth an enemy to God, |
| newref | silent | mosiah 2:40 | S-h | yes | 20 | yes | no | toward | no | I pray that ye should awake to a remembrance of the awful situation of those that have fallen into transgression. |
| newref | silent | mosiah 4:5 | S-h | no | 22 | yes | no | away | no | For behold, if the knowledge of the goodness of God at this time has awakened you to a sense of your nothingness, |
| newref | silent | mosiah 4:20 | S-h | no | 21 | yes | no | toward | no | And behold, even at this time, ye have been calling on his name, and begging for a remission of your sins. |
| newref | silent | mosiah 8:8 | S-h | yes | 20 | yes | no | toward | no | having discovered a land which had been peopled with a people who were as numerous as the hosts of Israel. |
| newref | silent | mosiah 10:12 | S-b | no | 17 | yes | no | toward | no | They were a wild, and ferocious, and a blood-thirsty people, believing in the tradition of their fathers, |
| newref | silent | mosiah 13:10 | S-d | yes | 16 | yes | no | away | no | after this, shall be as a type and a shadow of things which are to come. |
| newref | silent | mosiah 14:2 | S-b | no | 19 | yes | no | toward | no | For he shall grow up before him as a tender plant, and as a root out of dry ground; |
| newref | silent | mosiah 16:5 | S-a | yes | 15 | yes | no | away | no | Therefore he is as though there was no redemption made, being an enemy to God; |
| newref | silent | mosiah 18:32 | S-a | yes | 16 | yes | no | toward | no | But behold, it came to pass that the king, having discovered a movement among the people, |
| newref | silent | mosiah 21:35 | S-h | yes | 23 | yes | no | toward | no | They were desirous to be baptized as a witness and a testimony that they were willing to serve God with all their hearts; |
| newref | silent | mosiah 23:25 | S-a | yes | 19 | yes | no | away | no | while tilling the land round about, behold an army of the Lamanites was in the borders of the land. |
| newref | silent | mosiah 26:24 | S-b | no | 14 | yes | no | toward | no | they shall come forth, and shall have a place eternally at my right hand. |
| newref | silent | mosiah 28:1 | S-a | yes | 23 | yes | no | away | no | Now it came to pass that after the sons of Mosiah had done all these things, they took a small number with them |
| newref | silent | alma 2:1 | S-a/S-d | yes | 24 | yes | no | toward | no | And it came to pass in the commencement of the fifth year of their reign there began to be a contention among the people; |
| newref | silent | alma 2:30 | S-a | yes | 19 | yes | no | toward | no | And it came to pass that Alma, being a man of God, being exercised with much faith, cried, saying: |
| newref | silent | alma 3:22 | S-a | yes | 20 | yes | no | toward | no | Now Alma himself being afflicted with a wound did not go up to battle at this time against the Lamanites; |
| newref | silent | alma 4:14 | S-a/S-d | yes | 12 | no | no | away | no | Looking forward to that day, thus retaining a remission of their sins; |
| newref | silent | alma 5:3 | S-a/S-d | yes | 11 | no | no | toward | yes | he having power and authority from God to do these things, |
| newref | silent | alma 5:19 | S-h | no | 20 | yes | no | away | no | I say unto you, can ye look up to God at that day with a pure heart and clean hands? |
| newref | silent | alma 11:6 | S-b | no | 17 | yes | no | away | no | A senum of silver, an amnor of silver, an ezrom of silver, and an onti of silver. |
| newref | silent | alma 11:15 | S-a | yes | 16 | yes | no | away | no | A shiblon is half of a senum; therefore, a shiblon for half a measure of barley. |
| newref | silent | alma 11:45 | S-h | yes | 25 | yes | no | toward | yes | I say unto you that this mortal body is raised to an immortal body, that is from death, even from the first death unto life, |
| newref | silent | alma 12:16 | S-h | no | 21 | yes | no | toward | no | then is a time that whosoever dieth in his sins, as to a temporal death, shall also die a spiritual death; |
| newref | silent | alma 12:20 | S-a | yes | 18 | yes | no | toward | no | But there was one Antionah, who was a chief ruler among them, came forth and said unto him: |
| newref | silent | alma 12:24 | S-a | yes | 14 | yes | no | away | no | therefore this life became a probationary state; a time to prepare to meet God; |
| newref | silent | alma 12:31 | S-a | yes | 11 | no | no | away | no | knowing good from evil, placing themselves in a state to act, |
| newref | silent | alma 13:21 | S-b | no | 14 | yes | no | toward | no | he stretched forth his hand unto them and cried with a mighty voice, saying: |
| newref | silent | alma 15:3 | S-h | yes | 14 | yes | no | toward | no | And also Zeezrom lay sick at Sidom, with a burning fever, which was caused |
| newref | silent | alma 15:15 | S-d | yes | 21 | yes | no | away | no | But as to the people that were in the land of Ammonihah, they yet remained a hard-hearted and a stiffnecked people; |
| newref | silent | alma 22:27 | S-h | yes | 25 | yes | no | away | no | and on the west, and which was divided from the land of Zarahemla by a narrow strip of wilderness, which ran from the sea east |
| newref | silent | alma 24:22 | S-a/S-d | yes | 15 | yes | no | toward | no | And thus without meeting any resistance, they did slay a thousand and five of them; |
| newref | silent | alma 26:36 | S-h | no | 7 | no | no | toward | no | from its body in a strange land; |
| newref | silent | alma 26:36 | S-h | no | 21 | yes | no | toward | no | yea, I say, blessed be the name of my God, who has been mindful of us, wanderers in a strange land. |
| newref | silent | alma 30:13 | S-h | yes | 22 | yes | no | toward | no | O ye that are bound down under a foolish and a vain hope, why do ye yoke yourselves with such foolish things? |
| newref | silent | alma 31:17 | S-h | no | 24 | yes | no | toward | no | that we may not be led away after the foolish traditions of our brethren, which doth bind them down to a belief of Christ, |
| newref | silent | alma 34:12 | S-h | yes | 21 | yes | no | toward | no | therefore there can be nothing which is short of an infinite atonement which will suffice for the sins of the world. |
| newref | silent | alma 34:13 | S-a | yes | 19 | yes | no | toward | no | and then shall there be, or it is expedient there should be, a stop to the shedding of blood; |
| newref | silent | alma 34:41 | S-h | no | 19 | yes | no | away | no | and bear with those afflictions, with a firm hope that ye shall one day rest from all your afflictions. |
| newref | silent | alma 37:14 | S-h | yes | 24 | yes | no | toward | yes | and also which he will keep and preserve for a wise purpose in him, that he may show forth his power unto future generations. |
| newref | silent | alma 37:18 | S-h | no | 17 | yes | no | toward | no | For he promised unto them that he would preserve these things for a wise purpose in him, |
| newref | silent | alma 37:44 | S-h | no | 22 | yes | no | toward | no | For behold, it is as easy to give heed to the word of Christ, which will point to you a straight course |
| newref | silent | alma 37:44 | S-h | no | 24 | yes | no | toward | no | as it was for our fathers to give heed to this compass, which would point unto them a straight course to the promised land. |
| newref | silent | alma 37:45 | S-h | no | 24 | yes | no | toward | no | shall the words of Christ, if we follow their course, carry us beyond this vale of sorrow into a far better land of promise. |
| newref | silent | alma 42:1 | S-h | no | 21 | yes | no | toward | no | for ye do try to suppose that it is injustice that the sinner should be consigned to a state of misery. |
| newref | silent | alma 42:15 | S-b | no | 19 | yes | no | toward | no | to appease the demands of justice, that God might be a perfect, just God, and a merciful God also. |
| newref | silent | alma 42:16 | S-a | yes | 16 | yes | no | away | no | Now, repentance could not come unto men except there were a punishment, which also was eternal |
| newref | silent | alma 42:22 | S-b | no | 18 | yes | no | toward | no | But there is a law given, and a punishment affixed, and a repentance granted; which repentance, mercy claimeth; |
| newref | silent | alma 43:35 | S-h | yes | 21 | yes | no | toward | no | the army which was concealed on the south of the hill, which was led by a man whose name was Lehi, |
| newref | silent | alma 44:14 | S-b | no | 16 | yes | no | away | no | except ye will deliver up your weapons of war and depart with a covenant of peace. |
| newref | silent | alma 47:6 | S-h | no | 20 | yes | no | toward | no | being fixed in their minds with a determined resolution that they would not be subjected to go against the Nephites. |
| newref | silent | alma 47:10 | S-a | yes | 19 | yes | no | away | no | And it came to pass that when it was night he sent a secret embassy into the mount Antipas, |
| newref | silent | alma 49:8 | S-h | yes | 24 | yes | no | toward | no | But behold, to their uttermost astonishment, they were prepared for them, in a manner which never had been known among the children of Lehi. |
| newref | silent | alma 49:13 | S-b | yes | 19 | yes | no | toward | no | yea, their chief captains came forward and took an oath that they would destroy the people of that city. |
| newref | silent | alma 52:8 | S-h | yes | 20 | yes | no | away | no | that he should retain all the prisoners of the Lamanites as a ransom for those whom the Lamanites had taken. |
| newref | silent | alma 52:33 | S-b | no | 19 | yes | no | toward | no | And it came to pass that Jacob, being their leader, being also a Zoramite, and having an unconquerable spirit, |
| newref | silent | alma 53:4 | S-h | no | 22 | yes | no | away | no | until they had encircled the city of Bountiful round about with a strong wall of timbers and earth, to an exceeding height. |
| newref | silent | alma 54:3 | S-h | yes | 21 | yes | no | toward | no | therefore Moroni resolved upon a stratagem to obtain as many prisoners of the Nephites from the Lamanites as it were possible. |
| newref | silent | alma 55:4 | S-a | yes | 24 | yes | no | away | no | And now it came to pass that when Moroni had said these words, he caused that a search should be made among his men, |
| newref | silent | alma 57:26 | S-a | yes | 17 | yes | no | away | no | yea, that they should be spared while there was a thousand of our brethren who were slain. |
| newref | silent | alma 58:8 | S-h | no | 25 | yes | no | toward | no | But it came to pass that we did receive food, which was guarded to us by an army of two thousand men to our assistance; |
| newref | silent | alma 61:1 | S-a | yes | 19 | yes | no | away | no | after Moroni had sent his epistle unto the chief governor, he received an epistle from Pahoran, the chief governor. |
| newref | silent | helaman 1:16 | S-c | yes | 23 | yes | no | away | no | Therefore, the king of the Lamanites, whose name was Tubaloth, who was the son of Ammoron, supposing that Coriantumr, being a mighty man, |
| newref | silent | helaman 3:22 | S-h | no | 17 | yes | no | away | no | And it came to pass that the wars and contentions began to cease, in a small degree, |
| newref | silent | helaman 6:15 | S-h | no | 26 | yes | yes | toward | no | And it came to pass that in the sixty and sixth year of the reign of the judges, behold, Cezoram was murdered by an unknown hand |
| newref | silent | helaman 6:40 | S-b | no | 17 | yes | no | away | no | And thus we see that they were in an awful state, and ripening for an everlasting destruction. |
| newref | silent | helaman 10:3 | S-a | yes | 24 | yes | no | away | no | and all manner of iniquities--and it came to pass as he was thus pondering in his heart, behold, a voice came unto him saying: |
| newref | silent | helaman 11:18 | S-h | no | 24 | yes | no | toward | no | but they did esteem him as a great prophet, and a man of God, having great power and authority given unto him from God. |
| newref | silent | 3nephi 2:2 | S-b | no | 18 | yes | no | toward | no | and lead them away to believe that the doctrine of Christ was a foolish and a vain thing. |
| newref | silent | 3nephi 10:19 | S-a/S-d | yes | 19 | yes | no | away | no | Showing his body unto them, and ministering unto them; and an account of his ministry shall be given hereafter. |
| newref | silent | 3nephi 13:2 | S-a/S-d | yes | 14 | yes | no | away | no | Therefore, when ye shall do your alms do not sound a trumpet before you, |
| newref | silent | 3nephi 19:19 | S-a/S-b | yes | 22 | yes | no | away | no | And it came to pass that Jesus departed out of the midst of them, and went a little way off from them |
| newref | silent | 3nephi 26:12 | S-f | no | 10 | no | no | toward | no | And now I, Mormon, make an end of my sayings, |
| newref | silent | 3nephi 28:32 | S-d | no | 20 | yes | no | toward | no | Yea even among the Gentiles shall there be a great and marvelous work wrought by them, before that judgment day. |
| newref | silent | 3nephi 28:38 | S-a/S-d | yes | 15 | yes | no | away | no | that they might not taste of death there was a change wrought upon their bodies, |
| newref | silent | 4nephi 1:18 | S-a | yes | 16 | yes | no | away | no | yea, even they were blessed and prospered until an hundred and ten years had passed away; |
| newref | silent | mormon 2:9 | S-h | yes | 23 | yes | no | toward | no | and he came against us with an army of forty and four thousand. And behold, I withstood him with forty and two thousand. |
| newref | silent | mormon 4:2 | S-a | yes | 16 | yes | no | away | no | And while they were yet weary, a fresh army of the Lamanites did come upon them; |
| newref | silent | mormon 6:2 | S-h | yes | 12 | no | no | away | no | unto the land of Cumorah, by a hill which was called Cumorah, |
| newref | silent | mormon 9:15 | S-d | yes | 23 | yes | no | away | no | And now, O all ye that have imagined up unto yourselves a god who can do no miracles, I would ask of you, |
| newref | silent | ether 2:7 | S-h | no | 23 | yes | no | toward | no | even unto the land of promise, which was choice above all other lands, which the Lord God had preserved for a righteous people. |
| newref | silent | ether 9:24 | S-a | yes | 8 | no | no | toward | no | wherefore he lived until he was an hundred |
| newref | silent | ether 12:11 | S-d | no | 14 | yes | no | toward | no | But in the gift of his Son hath God prepared a more excellent way; |
| newref | silent | ether 12:33 | S-a | yes | 15 | yes | no | away | no | that thou mightest take it again to prepare a place for the children of men. |
| newref | silent | ether 13:5 | S-a | yes | 24 | yes | no | toward | no | and the Jerusalem from whence Lehi should come--after it should be destroyed it should be built up again, a holy city unto the Lord; |
| newref | silent | ether 13:5 | S-b | no | 15 | yes | no | toward | no | but it should be built up again, and become a holy city of the Lord; |
| newref | silent | moroni 8:18 | S-b | no | 14 | yes | no | toward | no | For I know that God is not a partial God, neither a changeable being; |
