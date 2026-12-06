# The 584 purpose sites that changed class with the fold, traced (2026-12-05)

For atu-method (a weight decision; m134). Tool: `5-machinery/scripts/purpose_class_trace.py` on the dumps of
`purpose_site_classes.py` (true pre-fold parse: the backup cache with `BOFM_AUDITED=0`; folded: the live parse). Per
site: the clause head's relation and governor before and after. Causes and flags are defined in the tool's docstring.

Changed sites: 584.

## By transition and cause

| transition | cause | sites |
|---|---|---|
| finite -> not purpose | clause relation advcl -> conj | 13 |
| finite -> not purpose | clause relation advcl -> acl | 2 |
| finite -> not purpose | governor moved | 2 |
| finite -> not purpose | opener mark -> mark | 2 |
| finite -> not purpose | clause relation advcl -> ccomp | 1 |
| finite -> not purpose | opener advmod -> mark | 1 |
| finite -> not purpose | clause relation advcl -> parataxis | 1 |
| infinitival -> not purpose | clause relation advcl -> xcomp | 111 |
| infinitival -> not purpose | clause relation advcl -> acl | 43 |
| infinitival -> not purpose | clause relation advcl -> obl | 10 |
| infinitival -> not purpose | clause relation advcl -> conj | 9 |
| infinitival -> not purpose | clause relation advcl -> csubj | 6 |
| infinitival -> not purpose | clause relation advcl -> parataxis | 2 |
| infinitival -> not purpose | other | 2 |
| infinitival -> not purpose | governor moved | 2 |
| infinitival -> not purpose | clause relation advcl -> csubj:pass | 2 |
| infinitival -> not purpose | clause relation advcl -> orphan | 1 |
| not purpose -> finite | clause relation ccomp -> advcl | 192 |
| not purpose -> finite | clause relation acl:relcl -> advcl | 32 |
| not purpose -> finite | clause relation conj -> advcl | 23 |
| not purpose -> finite | clause relation parataxis -> advcl | 20 |
| not purpose -> finite | clause relation acl -> advcl | 13 |
| not purpose -> finite | clause relation root -> advcl | 9 |
| not purpose -> finite | governor moved | 3 |
| not purpose -> finite | other | 3 |
| not purpose -> finite | subject / modal | 2 |
| not purpose -> finite | clause relation csubj -> advcl | 2 |
| not purpose -> finite | clause relation obl -> advcl | 2 |
| not purpose -> finite | clause relation csubj:pass -> advcl | 1 |
| not purpose -> finite | clause relation obl:unmarked -> advcl | 1 |
| not purpose -> finite | opener advmod -> advmod | 1 |
| not purpose -> finite | clause relation xcomp -> advcl | 1 |
| not purpose -> finite | clause relation advcl:relcl -> advcl | 1 |
| not purpose -> finite | clause relation reparandum -> advcl | 1 |
| not purpose -> infinitival | clause relation xcomp -> advcl | 37 |
| not purpose -> infinitival | clause relation acl -> advcl | 9 |
| not purpose -> infinitival | clause relation obl -> advcl | 6 |
| not purpose -> infinitival | clause relation conj -> advcl | 4 |
| not purpose -> infinitival | other | 3 |
| not purpose -> infinitival | clause relation csubj -> advcl | 3 |
| not purpose -> infinitival | opener mark -> mark | 2 |
| not purpose -> infinitival | clause relation advcl:relcl -> advcl | 1 |
| not purpose -> infinitival | clause relation root -> advcl | 1 |
| not purpose -> infinitival | governor moved | 1 |

## Detector flags (finite sites)

| transition | flag | sites |
|---|---|---|
| not purpose -> finite | result / degree | 4 |
| not purpose -> finite | speech / thought verb | 42 |

## Every site

| verse | opener | transition | cause | before: clause rel > governor | after | flags |
|---|---|---|---|---|---|---|
| 1nephi 11:11 | To | infinitival -> not purpose | clause relation advcl -> parataxis | advcl know > said | parataxis know > said |  |
| 1nephi 13:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp blind > done | advcl blind > done |  |
| 1nephi 13:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp pervert > done | advcl pervert > done |  |
| 1nephi 14:3 | that | not purpose -> finite | clause relation root -> advcl | root lead > ROOT | advcl lead > founded |  |
| 1nephi 15:17 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp show > meaneth | advcl show > come |  |
| 1nephi 16:38 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp deceive > says | advcl deceive > worketh |  |
| 1nephi 16:3 | that | not purpose -> finite | governor moved (now trailing) | advcl walk > murmur | advcl walk > righteous |  |
| 1nephi 16:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > exhort | xcomp keep > exhort |  |
| 1nephi 17:10 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp make > told | advcl make > told | speech / thought verb |
| 1nephi 17:11 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl blow > make | acl blow > bellows |  |
| 1nephi 17:11 | that | not purpose -> finite | governor moved (now trailing) | advcl wherewith > smite | advcl have > made |  |
| 1nephi 17:26 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > commanded | xcomp do > commanded |  |
| 1nephi 17:45 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl remember > slow | xcomp remember > slow |  |
| 1nephi 17:47 | lest | finite -> not purpose | clause relation advcl -> ccomp | advcl cast > fear | ccomp cast > fear |  |
| 1nephi 17:53 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > do | advcl know > do |  |
| 1nephi 17:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp find > go | advcl find > go |  |
| 1nephi 17:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp make > go | advcl make > go |  |
| 1nephi 18:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp show > suffer | advcl show > suffer |  |
| 1nephi 18:18 | even | infinitival -> not purpose | clause relation advcl -> xcomp | advcl carried > brought | xcomp carried > near |  |
| 1nephi 19:1 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl engraven > ore | advcl engraven > make |  |
| 1nephi 19:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl make > commanded | xcomp make > commanded |  |
| 1nephi 19:5 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp kept > do | advcl kept > do |  |
| 1nephi 20:11 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl polluted > suffer | xcomp polluted > suffer |  |
| 1nephi 21:20 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp dwell > give | advcl dwell > give |  |
| 1nephi 21:6 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis salvation > give | advcl salvation > give |  |
| 1nephi 21:8 | to | infinitival -> not purpose | clause relation advcl -> conj | advcl cause > establish | conj cause > establish |  |
| 1nephi 22:14 | to | not purpose -> infinitival | other | advcl ensnare > digged | advcl ensnare > digged |  |
| 1nephi 2:11 | to | not purpose -> infinitival | clause relation acl -> advcl | acl perish > things | advcl perish > led |  |
| 1nephi 3:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp accomplish > prepare | advcl accomplish > prepare |  |
| 1nephi 4:36 | that | finite -> not purpose | clause relation advcl -> acl | advcl know > tarry | acl know > cause |  |
| 1nephi 6:3 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl write > room | advcl write > desire |  |
| 1nephi 8:13 | that | not purpose -> finite | clause relation root -> advcl | root discover > ROOT | advcl discover > cast |  |
| 1nephi 8:14 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp behold > looked | advcl behold > looked |  |
| 2nephi 10:23 | to | infinitival -> not purpose | clause relation advcl -> parataxis | advcl choose > cheer | parataxis choose > act |  |
| 2nephi 10:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > restored | advcl come > restored |  |
| 2nephi 11:8 | that | not purpose -> finite | subject / modal | advcl see > write | advcl lift > write | speech / thought verb |
| 2nephi 13:13 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp judge > standeth | advcl judge > standeth |  |
| 2nephi 15:22 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl drink > Wo | acl drink > mighty |  |
| 2nephi 15:8 | that | not purpose -> finite | clause relation acl -> advcl | acl placed > place | advcl placed > join |  |
| 2nephi 17:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > eat | advcl know > eat |  |
| 2nephi 17:1 | to | not purpose -> infinitival | clause relation obl -> advcl | obl war > went | advcl war > went |  |
| 2nephi 18:19 | to | not purpose -> infinitival | clause relation acl -> advcl | acl hear > living | advcl hear > seek |  |
| 2nephi 20:19 | that | not purpose -> finite | clause relation csubj -> advcl | csubj write > few | advcl write > few |  |
| 2nephi 20:2 | that | not purpose -> finite | clause relation root -> advcl | root prey > ROOT | advcl prey > turn |  |
| 2nephi 25:18 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl come > more | acl come > Messiah |  |
| 2nephi 25:26 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > write | advcl know > write | speech / thought verb |
| 2nephi 25:27 | that | not purpose -> finite | clause relation acl -> advcl | acl know > law | advcl know > speak | speech / thought verb |
| 2nephi 26:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp whisper > give | advcl whisper > give |  |
| 2nephi 26:30 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl perish > suffer | xcomp perish > suffer |  |
| 2nephi 29:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp prove > do | advcl prove > do |  |
| 2nephi 2:13 | neither | infinitival -> not purpose | clause relation advcl -> acl | advcl act > been | acl act > things |  |
| 2nephi 2:21 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp repent > prolonged | advcl repent > prolonged |  |
| 2nephi 2:25 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > fell | advcl have > are |  |
| 2nephi 2:25 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp be > fell | advcl be > fell |  |
| 2nephi 2:8 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis know > save | advcl know > make |  |
| 2nephi 4:32 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis strict > walk | advcl strict > shut |  |
| 2nephi 5:14 | lest | not purpose -> finite | clause relation conj -> advcl | conj means > take | advcl come > make |  |
| 2nephi 5:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp afflicted > slay | advcl afflicted > slay |  |
| 2nephi 5:3 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl rule > belongs | csubj rule > belongs |  |
| 2nephi 8:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp loosed > hasteneth | advcl loosed > hasteneth |  |
| 2nephi 8:23 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp go > Bow | advcl go > Bow |  |
| 2nephi 8:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl rest > make | xcomp rest > make |  |
| 2nephi 9:1 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl know > things | advcl know > read | speech / thought verb |
| 2nephi 9:21 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp save > cometh | advcl save > cometh |  |
| 2nephi 9:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp stand > suffereth | advcl stand > suffereth |  |
| 2nephi 9:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp pass > suffereth | advcl pass > suffereth |  |
| 2nephi 9:3 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl rejoice > things | advcl rejoice > speak | speech / thought verb |
| 2nephi 9:8 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp rise > became | advcl rise > became |  |
| 3nephi 11:22 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl baptize > gave | acl baptize > power |  |
| 3nephi 11:32 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl repent > commandeth | xcomp repent > commandeth |  |
| 3nephi 12:1 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp baptize > given | advcl baptize > given |  |
| 3nephi 12:1 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl baptize > received | acl baptize > power |  |
| 3nephi 12:25 | lest | not purpose -> finite | clause relation parataxis -> advcl | parataxis get > Agree | advcl get > Agree |  |
| 3nephi 13:16 | that | not purpose -> finite | clause relation root -> advcl | root appear > ROOT | advcl appear > disfigure |  |
| 3nephi 13:1 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp seen > do | advcl seen > do |  |
| 3nephi 15:18 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl say > commanded | xcomp say > commanded |  |
| 3nephi 15:5 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp fulfil > come | advcl fulfil > come |  |
| 3nephi 16:14 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl go > suffer | xcomp go > suffer |  |
| 3nephi 16:1 | to | not purpose -> infinitival | clause relation advcl:relcl -> advcl | advcl:relcl minister > whither | advcl minister > been |  |
| 3nephi 17:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl speak > commanded | xcomp speak > commanded |  |
| 3nephi 18:15 | lest | not purpose -> finite | clause relation parataxis -> advcl | parataxis tempted > say | advcl tempted > watch |  |
| 3nephi 18:24 | that | not purpose -> finite | clause relation acl -> advcl | acl shine > light | advcl shine > hold |  |
| 3nephi 18:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp fulfil > go | advcl fulfil > go |  |
| 3nephi 18:28 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl partake > suffer | xcomp partake > suffer |  |
| 3nephi 18:31 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp destroy > numbered | advcl destroy > numbered |  |
| 3nephi 18:37 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl give > gave | acl give > power |  |
| 3nephi 18:8 | that | not purpose -> finite | clause relation acl -> advcl | acl drink > multitude | advcl drink > give |  |
| 3nephi 1:23 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl have > began | xcomp have > began |  |
| 3nephi 1:24 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl observe > expedient | csubj observe > expedient |  |
| 3nephi 1:5 | for | infinitival -> not purpose | clause relation advcl -> acl | advcl fulfilled > past | acl fulfilled > time |  |
| 3nephi 1:7 | lest | not purpose -> finite | clause relation conj -> advcl | conj means > came | advcl come > sorrowful |  |
| 3nephi 1:8 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis know > watch | advcl know > watch |  |
| 3nephi 20:36 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pass > brought | xcomp pass > brought |  |
| 3nephi 20:5 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp drink > gave | advcl drink > gave |  |
| 3nephi 21:1 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > give | advcl know > give |  |
| 3nephi 21:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp gathered > assist | advcl gathered > assist |  |
| 3nephi 21:2 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl know > Gentiles | advcl know > made |  |
| 3nephi 21:6 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp show > behooveth | advcl show > come |  |
| 3nephi 21:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > sign | advcl know > sign |  |
| 3nephi 26:17 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl baptize > began | xcomp baptize > began |  |
| 3nephi 26:9 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp try > expedient | advcl try > have |  |
| 3nephi 27:14 | that | finite -> not purpose | clause relation advcl -> conj | advcl draw > lifted | conj draw > lifted |  |
| 3nephi 28:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > desire | advcl come > have |  |
| 3nephi 2:12 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl take > compelled | xcomp take > compelled |  |
| 3nephi 2:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl believe > lead | xcomp believe > lead |  |
| 3nephi 3:10 | that | not purpose -> finite | clause relation conj -> advcl | conj recover > deliver | advcl recover > deliver |  |
| 3nephi 3:16 | to | not purpose -> infinitival | clause relation acl -> advcl | acl do > might | advcl do > exert |  |
| 3nephi 3:7 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl be > brethren | advcl like > become |  |
| 3nephi 4:4 | that | not purpose -> finite | clause relation conj -> advcl | conj subsist > was | advcl subsist > reserved |  |
| 3nephi 6:14 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > willing | xcomp keep > willing |  |
| 3nephi 6:15 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl do > had | acl do > stirring |  |
| 3nephi 6:16 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > lead | xcomp do > lead |  |
| 3nephi 6:22 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl condemn > have | acl condemn > power |  |
| 3nephi 6:29 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl destroy > enter | acl destroy > covenant |  |
| 3nephi 6:30 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl destroy > did | xcomp destroy > covenant |  |
| 3nephi 6:3 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl keep > entered | acl keep > covenant |  |
| 3nephi 6:3 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl have > numbers | advcl have > granted |  |
| 3nephi 6:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl prosper > began | xcomp prosper > began |  |
| 3nephi 7:11 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl destroy > entered | acl destroy > covenant |  |
| 3nephi 7:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > given | advcl know > given |  |
| 3nephi 9:13 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp heal > converted | advcl heal > return |  |
| 3nephi 9:5 | and | infinitival -> not purpose | clause relation advcl -> conj | advcl come > hide | conj inhabitants > city |  |
| 3nephi 9:5 | to | not purpose -> infinitival | other | advcl hide > covered | advcl hide > covered |  |
| 4nephi 1:12 | both | not purpose -> infinitival | clause relation conj -> advcl | conj meeting > continuing | advcl pray > meeting |  |
| 4nephi 1:12 | to | infinitival -> not purpose | other | advcl pray > meeting | advcl pray > meeting |  |
| 4nephi 1:34 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl build > led | xcomp build > led |  |
| 4nephi 1:42 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl build > began | xcomp build > began |  |
| 4nephi 1:5 | to | infinitival -> not purpose | clause relation advcl -> orphan | advcl receive > blind | orphan receive > blind |  |
| alma 10:25 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > yield | advcl have > yield |  |
| alma 10:7 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp see > journeying | advcl see > journeying |  |
| alma 11:20 | that | not purpose -> finite | clause relation conj -> advcl | conj have > stir | advcl have > stir |  |
| alma 11:25 | that | not purpose -> finite | clause relation csubj -> advcl | csubj have > desire | advcl have > desire |  |
| alma 11:25 | cause | infinitival -> not purpose | governor moved | advcl destroy > have | advcl have > desire |  |
| alma 11:44 | to | not purpose -> infinitival | clause relation acl -> advcl | acl judged > Spirit | advcl judged > arraigned |  |
| alma 12:14 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl fall > command | xcomp fall > command |  |
| alma 12:25 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pass > bring | xcomp pass > bring |  |
| alma 12:30 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl call > began | xcomp call > began |  |
| alma 12:31 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl act > placing | acl act > state |  |
| alma 12:31 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl act > placed | acl act > state |  |
| alma 12:4 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl set > people | advcl set > deceive |  |
| alma 12:6 | that | not purpose -> finite | clause relation conj -> advcl | conj bring > snare | advcl bring > laid |  |
| alma 12:6 | that | finite -> not purpose | clause relation advcl -> conj | advcl encircle > bring | conj encircle > bring |  |
| alma 12:6 | that | finite -> not purpose | clause relation advcl -> conj | advcl chain > bring | conj chain > bring |  |
| alma 12:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > given | advcl know > given |  |
| alma 13:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp look > given | advcl look > given |  |
| alma 13:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp enter > given | advcl enter > look |  |
| alma 13:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > declare | advcl have > declare | speech / thought verb |
| alma 13:24 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl receive > preparing | xcomp receive > preparing |  |
| alma 13:26 | that | not purpose -> finite | clause relation csubj:pass -> advcl | csubj:pass fulfilled > made | advcl fulfilled > made |  |
| alma 13:28 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp tempted > watch | advcl tempted > watch |  |
| alma 13:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > grant | advcl bring > grant |  |
| alma 13:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bound > grant | advcl bound > grant |  |
| alma 13:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp suffer > grant | advcl suffer > grant |  |
| alma 13:6 | to | not purpose -> infinitival | clause relation root -> advcl | root teach > ROOT | advcl teach > called |  |
| alma 13:6 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp enter > teach | advcl enter > teach | speech / thought verb |
| alma 14:15 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl save > had | acl save > power |  |
| alma 14:19 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl deliver > have | acl deliver > power |  |
| alma 14:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp hunger > withhold | advcl hunger > withhold |  |
| alma 15:12 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl preach > began | xcomp preach > began |  |
| alma 15:13 | to | not purpose -> infinitival | clause relation csubj -> advcl | csubj baptize > desirous | advcl baptize > consecrated |  |
| alma 16:17 | that | not purpose -> finite | clause relation conj -> advcl | conj enter > receive | advcl enter > receive |  |
| alma 16:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl obtain > desirous | xcomp obtain > desirous |  |
| alma 16:5 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl know > desired | xcomp know > desired |  |
| alma 17:16 | that | not purpose -> finite | clause relation conj -> advcl | conj bring > undertaken | advcl bring > undertaken |  |
| alma 17:29 | in | finite -> not purpose | governor moved (now trailing) | advcl restoring > win | advcl restoring > show |  |
| alma 17:29 | that | not purpose -> finite | other | advcl win > show | advcl win > show | speech / thought verb |
| alma 17:33 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp scatter > stood | advcl scatter > stood |  |
| alma 17:34 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp contend > stood | advcl contend > stood |  |
| alma 17:35 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp scatter > stood | advcl scatter > stood |  |
| alma 17:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp provide > did | advcl provide > did |  |
| alma 17:9 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl go > grant | acl go > portion |  |
| alma 17:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp instrument > abide | advcl instrument > grant |  |
| alma 19:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp let > went | advcl let > went |  |
| alma 1:7 | to | not purpose -> infinitival | governor moved (now trailing) | advcl preach > met | advcl preach > going |  |
| alma 20:13 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp deceive > come | advcl deceive > come |  |
| alma 20:13 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp rob > deceive | advcl rob > deceive |  |
| alma 20:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp release > go | advcl release > go |  |
| alma 20:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp smite > drew | advcl smite > drew |  |
| alma 20:27 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl learn > desirous | xcomp learn > desirous |  |
| alma 20:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp deliver > go | advcl deliver > go |  |
| alma 21:7 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp redeem > come | advcl redeem > come |  |
| alma 22:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > do | advcl have > do |  |
| alma 22:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp filled > receive | advcl filled > receive |  |
| alma 22:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp born > do | advcl born > do |  |
| alma 22:18 | and | finite -> not purpose | clause relation advcl -> conj | advcl raised > give | conj raised > know |  |
| alma 22:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp assemble > granted | advcl assemble > build |  |
| alma 23:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > sent | advcl have > sent |  |
| alma 24:11 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl repent > do | csubj repent > all |  |
| alma 24:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp perish > known | advcl perish > made |  |
| alma 24:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp made > visit | advcl made > visit |  |
| alma 24:15 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl get > much | csubj get > much |  |
| alma 24:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp kept > hide | advcl kept > hide |  |
| alma 24:15 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl stand > brought | xcomp stand > brought |  |
| alma 24:15 | to | not purpose -> infinitival | opener mark -> mark | advcl judged > brought | advcl judged > brought |  |
| alma 24:5 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl destroy > saw | acl destroy > preparations |  |
| alma 24:5 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp hold > came | advcl hold > came |  |
| alma 26:22 | to | infinitival -> not purpose | clause relation advcl -> csubj:pass | advcl bring > given | csubj:pass bring > given |  |
| alma 26:22 | to | infinitival -> not purpose | clause relation advcl -> csubj:pass | advcl bring > given | csubj:pass bring > given |  |
| alma 26:23 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl scorn > laughed | obl scorn > laughed |  |
| alma 26:30 | that | not purpose -> finite | clause relation conj -> advcl | conj means > suffered | advcl means > suffered |  |
| alma 26:34 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl slain > suffer | xcomp slain > suffer |  |
| alma 26:6 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl carry > whithersoever | xcomp carry > listeth |  |
| alma 27:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp inherit > do | advcl inherit > do |  |
| alma 27:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp maintain > assist | advcl maintain > assist |  |
| alma 27:28 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl take > prevailed | xcomp take > prevailed |  |
| alma 27:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl destroy > began | xcomp destroy > began |  |
| alma 28:13 | to | not purpose -> infinitival | other | advcl ensnare > devised | advcl ensnare > devised |  |
| alma 2:10 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp subject > did | advcl subject > did |  |
| alma 2:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp instrument > pass | advcl instrument > spare |  |
| alma 30:22 | to | not purpose -> infinitival | clause relation acl -> advcl | acl interrupt > Christ | advcl interrupt > teach |  |
| alma 30:23 | to | not purpose -> infinitival | clause relation conj -> advcl | conj usurp > laid | advcl usurp > laid |  |
| alma 30:30 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl blaspheme > went | xcomp blaspheme > went |  |
| alma 30:35 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp get > preach | advcl get > preach |  |
| alma 30:42 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > put | advcl have > put |  |
| alma 30:42 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl destroy > devices | advcl destroy > working |  |
| alma 30:54 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp taken > besought | advcl taken > pray | speech / thought verb |
| alma 31:17 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp led > thank | advcl led > elected |  |
| alma 31:1 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl bow > leading | xcomp bow > leading |  |
| alma 31:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bear > give | advcl bear > give |  |
| alma 31:31 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp suffer > grant | advcl suffer > have |  |
| alma 31:33 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bear > grant | advcl bear > have |  |
| alma 31:35 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > give | advcl bring > give |  |
| alma 31:5 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > lead | xcomp do > lead |  |
| alma 32:12 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis humble > well | advcl humble > cast |  |
| alma 32:19 | cause | infinitival -> not purpose | clause relation advcl -> conj | advcl believe > hath | conj hath > believeth |  |
| alma 32:28 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp planted > give | advcl planted > give |  |
| alma 32:36 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl try > seed | advcl try > plant |  |
| alma 32:42 | that | not purpose -> finite | clause relation root -> advcl | root take > ROOT | advcl take > nourishing |  |
| alma 32:5 | to | infinitival -> not purpose | other | advcl build > labored | advcl build > labored |  |
| alma 33:19 | that | not purpose -> finite | subject / modal | advcl look > raised | advcl live > raised |  |
| alma 33:1 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp obtain > know | advcl obtain > believe | speech / thought verb |
| alma 33:22 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pass > bring | xcomp pass > bring |  |
| alma 34:15 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl bring > bring | acl bring > intent |  |
| alma 34:15 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl have > men | advcl have > bringeth |  |
| alma 34:24 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis prosper > Cry | advcl prosper > Cry | speech / thought verb |
| alma 34:25 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis increase > Cry | advcl increase > Cry | speech / thought verb |
| alma 34:39 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp led > exhort | advcl led > watchful |  |
| alma 34:39 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp overpower > exhort | advcl overpower > watchful |  |
| alma 34:39 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp become > exhort | advcl become > watchful |  |
| alma 35:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp give > caused | advcl give > caused |  |
| alma 36:15 | that | not purpose -> finite | clause relation conj -> advcl | conj brought > banished | advcl brought > banished |  |
| alma 36:17 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl atone > prophesy | acl atone > coming |  |
| alma 36:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > labored | advcl bring > labored |  |
| alma 36:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > labored | advcl bring > labored |  |
| alma 36:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp born > labored | advcl born > labored |  |
| alma 37:21 | that | not purpose -> finite | clause relation conj -> advcl | conj made > speak | advcl made > keep |  |
| alma 37:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp fulfilled > prepared | advcl fulfilled > prepared |  |
| alma 37:27 | lest | not purpose -> finite | clause relation obl:unmarked -> advcl | obl:unmarked peradventure > fall | advcl fall > keep |  |
| alma 37:30 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp declare > came | advcl declare > came |  |
| alma 37:35 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > learn | xcomp keep > learn |  |
| alma 37:46 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp live > prepared | advcl live > prepared | result / degree |
| alma 38:12 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp filled > see | advcl filled > bridle |  |
| alma 38:13 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp heard > pray | advcl heard > pray |  |
| alma 38:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl look > commenced | xcomp look > commenced |  |
| alma 38:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp learn > told | advcl learn > told | speech / thought verb |
| alma 38:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp learn > told | advcl learn > told | speech / thought verb |
| alma 39:15 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp take > come | advcl take > come |  |
| alma 39:15 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp declare > cometh | advcl declare > cometh |  |
| alma 39:16 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl declare > ministry | acl declare > ministry |  |
| alma 39:16 | that | not purpose -> finite | clause relation conj -> advcl | conj prepare > ministry | advcl prepare > come |  |
| alma 3:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp separated > set | advcl separated > set |  |
| alma 3:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > turn | advcl have > turn |  |
| alma 3:26 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl obey > listed | xcomp obey > listed |  |
| alma 40:21 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl stand > brought | xcomp stand > brought |  |
| alma 40:3 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pass > bringeth | xcomp pass > bringeth |  |
| alma 40:3 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl know > God | advcl know > inquired |  |
| alma 40:9 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp know > inquired | advcl know > inquired |  |
| alma 41:8 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp walk > prepared | advcl walk > prepared |  |
| alma 42:15 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl perfect > demands | advcl God > atoneth |  |
| alma 42:2 | to | not purpose -> infinitival | clause relation obl -> advcl | obl ground > sent | advcl till > sent |  |
| alma 42:4 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl repent > granted | acl repent > time |  |
| alma 43:13 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl withstand > compelled | xcomp withstand > compelled |  |
| alma 43:15 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl meet > prepared | xcomp meet > prepared |  |
| alma 43:25 | lest | not purpose -> finite | clause relation obl -> advcl | obl means > leaving | advcl come > leaving |  |
| alma 43:33 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl meet > prepared | xcomp meet > prepared |  |
| alma 43:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > did | advcl bring > did |  |
| alma 43:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp preserve > did | advcl preserve > did |  |
| alma 43:8 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp usurp > did | advcl usurp > did |  |
| alma 43:9 | and | finite -> not purpose | clause relation advcl -> conj | advcl preserve > support | conj houses > lands |  |
| alma 43:9 | that | not purpose -> finite | other | advcl preserve > support | advcl preserve > support |  |
| alma 43:9 | and | finite -> not purpose | clause relation advcl -> conj | advcl preserve > support | conj preserve > preserve |  |
| alma 44:12 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slay > rushed | advcl slay > rushed |  |
| alma 44:16 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl anger > stir | obl anger > stir |  |
| alma 44:20 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl depart > suffered | xcomp depart > suffered |  |
| alma 44:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp shed > come | advcl shed > come |  |
| alma 44:2 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp battle > come | advcl battle > come |  |
| alma 46:19 | that | not purpose -> finite | governor moved | advcl see > went | advcl see > waving |  |
| alma 46:20 | that | not purpose -> finite | clause relation acl -> advcl | acl bless > covenant | advcl bless > enter |  |
| alma 46:30 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp obtain > do | advcl obtain > do |  |
| alma 46:31 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl keep > entered | acl keep > covenant |  |
| alma 46:34 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl establish > had | acl establish > power |  |
| alma 46:35 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl support > enter | acl support > covenant |  |
| alma 47:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp destroyed > pled | advcl destroyed > pled |  |
| alma 47:16 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl accomplish > thing | advcl accomplish > desired |  |
| alma 47:17 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl appoint > killed | csubj appoint > custom |  |
| alma 47:17 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl leader > appoint | xcomp leader > appoint |  |
| alma 47:21 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > go | obl battle > go |  |
| alma 47:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slain > pursue | advcl slain > pursue |  |
| alma 47:4 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl dethrone > laid | acl dethrone > plan |  |
| alma 48:10 | and | finite -> not purpose | clause relation advcl -> conj | advcl live > preparing | conj live > support |  |
| alma 48:13 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl defend > sworn | xcomp defend > sworn |  |
| alma 48:23 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl meet > unprepared | xcomp meet > unprepared |  |
| alma 49:14 | even | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp exceed > become | advcl exceed > become |  |
| alma 49:17 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl attack > sworn | xcomp attack > sworn |  |
| alma 49:20 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl smite > prepared | xcomp smite > prepared |  |
| alma 4:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > gave | advcl have > gave |  |
| alma 4:17 | to | not purpose -> infinitival | clause relation obl -> advcl | obl judge > sat | advcl judge > sat |  |
| alma 4:19 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp go > did | advcl go > did |  |
| alma 4:3 | cause | infinitival -> not purpose | governor moved | advcl mourn > had | advcl had > great |  |
| alma 4:9 | even | infinitival -> not purpose | clause relation advcl -> acl | advcl exceed > were | acl exceed > pride |  |
| alma 50:10 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl secure > fortifications | advcl secure > erect |  |
| alma 50:15 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl build > began | xcomp build > began |  |
| alma 50:26 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl slay > determined | xcomp slay > determined |  |
| alma 50:39 | yea | infinitival -> not purpose | clause relation advcl -> conj | advcl support > grant | conj support > judge |  |
| alma 51:15 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl compel > give | acl compel > power |  |
| alma 51:6 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl maintain > sworn | xcomp maintain > sworn |  |
| alma 52:10 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp take > desiring | advcl take > seek |  |
| alma 52:16 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl make > received | acl make > orders |  |
| alma 52:19 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp cause > do | advcl cause > do |  |
| alma 52:19 | or | finite -> not purpose | clause relation advcl -> conj | advcl flatter > cause | conj flatter > cause |  |
| alma 52:23 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl overpower > supposing | xcomp overpower > supposing |  |
| alma 52:26 | to | not purpose -> infinitival | clause relation acl -> advcl | acl meet > remainder | advcl meet > marched |  |
| alma 52:28 | lest | not purpose -> finite | clause relation parataxis -> advcl | parataxis obtain > fled | advcl obtain > fled |  |
| alma 52:30 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl overtake > desirous | xcomp overtake > desirous |  |
| alma 52:9 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl harass > have | acl harass > power |  |
| alma 53:17 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl fight > entered | acl fight > covenant |  |
| alma 54:20 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis preserve > grant | advcl preserve > grant |  |
| alma 55:10 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > go | obl battle > go |  |
| alma 55:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp find > caused | advcl find > caused |  |
| alma 56:20 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl maintain > commanded | xcomp maintain > commanded |  |
| alma 56:23 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl fall > pass | xcomp fall > desirous |  |
| alma 57:34 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl assist > time | advcl assist > arrive |  |
| alma 58:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp discover > sent | advcl discover > sent |  |
| alma 58:19 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slay > overtake | advcl slay > overtake |  |
| alma 58:22 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl led > suffer | xcomp led > suffer |  |
| alma 58:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp receive > expedient | advcl receive > wait |  |
| alma 58:8 | yea | infinitival -> not purpose | clause relation advcl -> conj | advcl contend > falling | conj contend > defend |  |
| alma 58:9 | lest | not purpose -> finite | clause relation conj -> advcl | conj come > grieved | advcl come > filled |  |
| alma 59:2 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl rejoice > land | advcl rejoice > make |  |
| alma 59:3 | insomuch | finite -> not purpose | opener advmod -> mark | advcl maintain > gathered | advcl maintain > gathered |  |
| alma 59:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl lay > began | xcomp lay > began |  |
| alma 59:4 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl obtain > plan | advcl obtain > lay |  |
| alma 59:5 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > go | obl battle > go |  |
| alma 5:3 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl do > having | acl do > power |  |
| alma 5:46 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > prayed | advcl know > prayed | speech / thought verb |
| alma 5:49 | yea | infinitival -> not purpose | clause relation advcl -> xcomp | advcl preach > order | xcomp preach > called |  |
| alma 5:60 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl enter > suffer | xcomp enter > suffer |  |
| alma 5:62 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis partakers > Come | advcl partakers > Come |  |
| alma 60:13 | that | not purpose -> finite | clause relation root -> advcl | root come > ROOT | advcl come > suffereth |  |
| alma 61:12 | so | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > command | xcomp do > command |  |
| alma 61:7 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > come | obl battle > come |  |
| alma 61:9 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl preserve > seat | advcl preserve > retain |  |
| alma 62:27 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl join > desirous | xcomp join > desirous |  |
| alma 62:43 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp spend > retired | advcl spend > retired |  |
| alma 62:44 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl preach > take | xcomp preach > take |  |
| alma 7:12 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp filled > take | advcl filled > take |  |
| alma 7:12 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp loose > take | advcl loose > take |  |
| alma 7:15 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl keep > enter | acl keep > covenant |  |
| alma 8:17 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp destroy > study | advcl destroy > study |  |
| alma 8:31 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp show > done | advcl show > done |  |
| alma 9:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp destroyed > waxed | advcl destroyed > waxed |  |
| alma 9:26 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl hear > quick | xcomp hear > quick |  |
| enos 1:13 | even | not purpose -> finite | opener advmod -> advmod | advcl power > brought | advcl power > brought | result / degree |
| enos 1:13 | that | not purpose -> finite | clause relation conj -> advcl | conj brought > brought | advcl brought > brought |  |
| enos 1:20 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl restore > seek | xcomp restore > seek |  |
| ether 10:33 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl destroy > sought | xcomp destroy > sought |  |
| ether 10:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl spread > began | xcomp spread > began |  |
| ether 12:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp humble > give | advcl humble > give |  |
| ether 12:41 | that | not purpose -> finite | clause relation conj -> advcl | conj abide > commend | advcl you > commend |  |
| ether 12:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl glorify > led | xcomp glorify > led |  |
| ether 14:28 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > invite | obl battle > invite |  |
| ether 15:19 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl destroyed > blindness | advcl destroyed > given |  |
| ether 1:34 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp understand > confound | advcl understand > confound |  |
| ether 1:38 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp receive > let | advcl receive > let | result / degree |
| ether 2:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > cometh | advcl know > cometh |  |
| ether 2:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp repent > cometh | advcl repent > cometh |  |
| ether 2:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > cometh | advcl bring > cometh |  |
| ether 2:23 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > do | advcl have > do |  |
| ether 2:25 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > prepare | advcl have > prepare |  |
| ether 3:21 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl go > heard | xcomp go > suffer |  |
| ether 3:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp shine > prepare | advcl shine > prepare |  |
| ether 3:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > shine | advcl have > shine |  |
| ether 5:1 | in | finite -> not purpose | opener mark -> mark | advcl translate > touch | advcl translate > touch |  |
| ether 6:19 | that | not purpose -> finite | clause relation acl -> advcl | acl number > people | advcl number > gather |  |
| ether 6:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp subsist > pass | advcl subsist > prepared |  |
| ether 8:16 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl gain > sought | xcomp gain > help |  |
| ether 8:17 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > leading | xcomp do > leading |  |
| ether 8:26 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl done > things | advcl done > write | speech / thought verb |
| ether 9:16 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl take > began | xcomp take > began |  |
| helaman 10:16 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp cast > take | advcl cast > take |  |
| helaman 11:28 | to | not purpose -> infinitival | clause relation acl -> advcl | acl search > mountains | advcl search > sent |  |
| helaman 11:36 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl forget > began | xcomp forget > began |  |
| helaman 11:8 | lest | not purpose -> finite | clause relation conj -> advcl | conj cry > know | advcl fulfilled > turn |  |
| helaman 12:22 | therefore | finite -> not purpose | clause relation advcl -> parataxis | advcl saved > saved | parataxis declared > wo |  |
| helaman 12:24 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp restored > grant | advcl restored > brought |  |
| helaman 12:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > slow | xcomp do > slow |  |
| helaman 13:1 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > observe | xcomp keep > observe |  |
| helaman 13:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > declare | advcl have > declare | speech / thought verb |
| helaman 14:19 | lest | not purpose -> finite | clause relation conj -> advcl | conj suffer > repent | advcl suffer > repent |  |
| helaman 14:2 | to | not purpose -> infinitival | clause relation csubj -> advcl | csubj redeem > cometh | advcl redeem > cometh |  |
| helaman 15:6 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp bring > striving | advcl bring > striving |  |
| helaman 15:9 | lest | not purpose -> finite | clause relation xcomp -> advcl | xcomp take > fear | advcl sin > fear |  |
| helaman 16:22 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl do > stir | xcomp do > stir |  |
| helaman 16:5 | that | not purpose -> finite | clause relation root -> advcl | root know > ROOT | advcl know > Telling | speech / thought verb |
| helaman 16:5 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp baptized > went | advcl baptized > went |  |
| helaman 1:13 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl judge > appointed | xcomp judge > appointed |  |
| helaman 1:13 | to | not purpose -> infinitival | clause relation conj -> advcl | conj reign > judge | advcl reign > appointed |  |
| helaman 1:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp pitch > came | advcl pitch > came |  |
| helaman 1:7 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl rise > flatter | xcomp rise > flatter |  |
| helaman 2:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl fill > appointed | xcomp fill > appointed |  |
| helaman 2:8 | to | infinitival -> not purpose | clause relation advcl -> csubj | advcl murder > belonged | csubj murder > object |  |
| helaman 3:30 | to | not purpose -> infinitival | clause relation conj -> advcl | conj sit > land | advcl sit > land |  |
| helaman 4:19 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl obtain > abandon | acl obtain > design |  |
| helaman 4:3 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl stir > did | xcomp stir > endeavor |  |
| helaman 5:10 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp redeem > come | advcl redeem > come |  |
| helaman 5:18 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp speak > given | advcl speak > given |  |
| helaman 5:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slay > take | advcl slay > take |  |
| helaman 5:23 | lest | finite -> not purpose | clause relation advcl -> acl | advcl burned > lay | acl burned > fear |  |
| helaman 5:40 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp removed > do | advcl removed > do |  |
| helaman 5:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl preach > took | xcomp preach > took |  |
| helaman 5:7 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp said > would | advcl said > do |  |
| helaman 5:8 | to | not purpose -> infinitival | clause relation acl -> advcl | acl lay > things | advcl lay > do |  |
| helaman 7:11 | that | not purpose -> finite | clause relation acl -> advcl | acl know > multitudes | advcl know > came |  |
| helaman 7:14 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl pour > tower | advcl pour > got |  |
| helaman 7:21 | to | infinitival -> not purpose | clause relation advcl -> conj | advcl praised > get | conj praised > get |  |
| helaman 7:22 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl withstand > done | acl withstand > strength |  |
| helaman 7:26 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl enter > suffered | xcomp enter > suffered |  |
| helaman 7:7 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > entreated | xcomp keep > firm |  |
| helaman 8:10 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl speak > began | xcomp speak > began |  |
| helaman 8:11 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl smite > gave | acl smite > power |  |
| helaman 9:19 | that | not purpose -> finite | clause relation acl -> advcl | acl cross > ways | advcl cross > question |  |
| helaman 9:19 | that | not purpose -> finite | clause relation acl -> advcl | acl accuse > ways | advcl accuse > question |  |
| helaman 9:23 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > testified | advcl know > testified | speech / thought verb |
| helaman 9:5 | lest | not purpose -> finite | clause relation obl -> advcl | obl judgments > came | advcl come > came |  |
| jacob 1:7 | lest | not purpose -> finite | clause relation conj -> advcl | conj means > enter | advcl swear > enter |  |
| jacob 2:17 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis rich > familiar | advcl rich > familiar |  |
| jacob 2:2 | and | finite -> not purpose | clause relation advcl -> conj | advcl rid > magnify | conj rid > magnify |  |
| jacob 2:9 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl admonish > constrained | xcomp admonish > constrained |  |
| jacob 4:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp stumble > done | advcl stumble > done |  |
| jacob 4:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp learn > look | advcl learn > look |  |
| jacob 4:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > written | advcl know > written | speech / thought verb |
| jacob 4:7 | that | not purpose -> finite | clause relation acl -> advcl | acl know > weakness | advcl know > showeth | speech / thought verb |
| jacob 4:7 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl do > have | acl do > power |  |
| jacob 5:13 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp preserve > do | advcl preserve > do |  |
| jacob 5:16 | to | not purpose -> infinitival | clause relation obl -> advcl | obl labor > went | advcl labor > went |  |
| jacob 5:19 | that | not purpose -> finite | clause relation conj -> advcl | conj lay > brought | advcl lay > go |  |
| jacob 5:21 | to | not purpose -> infinitival | clause relation csubj -> advcl | csubj plant > comest | advcl plant > comest |  |
| jacob 5:37 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp cast > become | advcl cast > become |  |
| jacob 5:37 | to | not purpose -> infinitival | opener mark -> mark | advcl preserve > do | advcl preserve > do |  |
| jacob 5:53 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp preserve > do | advcl preserve > do |  |
| jacob 5:53 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp perish > do | advcl perish > do |  |
| jacob 5:54 | that | finite -> not purpose | governor moved (no longer trailing) | advcl preserve > the | advcl preserve > take |  |
| jacob 5:59 | that | not purpose -> finite | clause relation root -> advcl | root do > ROOT | advcl take > do |  |
| jacob 5:60 | that | not purpose -> finite | clause relation conj -> advcl | conj bring > preserved | advcl bring > preserved |  |
| jacob 5:61 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis prepare > go | advcl prepare > labor |  |
| jacob 5:61 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis bring > go | advcl bring > prepare |  |
| jacob 5:63 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl nourished > last | advcl nourished > dig |  |
| jacob 5:66 | that | not purpose -> finite | clause relation conj -> advcl | conj equal > clear | advcl equal > clear |  |
| jacob 7:24 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl destroy > sought | xcomp destroy > sought |  |
| jacob 7:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp overthrow > did | advcl overthrow > did |  |
| jacob 7:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp lead > labored | advcl lead > labored |  |
| jarom 1:1 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl kept > commandment | advcl kept > write | speech / thought verb |
| jarom 1:5 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > observed | xcomp keep > observed |  |
| mormon 2:18 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl make > forbear | xcomp make > forbear |  |
| mormon 3:11 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl commander > refuse | xcomp commander > refuse |  |
| mormon 3:1 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp battle > come | advcl battle > come |  |
| mormon 3:20 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > write | advcl know > write | speech / thought verb |
| mormon 3:20 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp judged > stand | advcl judged > stand |  |
| mormon 5:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp clasped > repented | advcl clasped > repented |  |
| mormon 5:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp persuaded > go | advcl persuaded > go |  |
| mormon 5:24 | lest | finite -> not purpose | clause relation advcl -> conj | advcl go > come | conj go > come |  |
| mormon 7:1 | if | finite -> not purpose | opener mark -> mark | advcl give > speak | advcl so > speak |  |
| mormon 7:7 | to | infinitival -> not purpose | clause relation advcl -> conj | advcl sing > given | conj sing > dwell |  |
| mormon 8:14 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp get > have | advcl get > have |  |
| mormon 8:25 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl bring > suffer | xcomp bring > suffer |  |
| mormon 9:28 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp consume > ask | advcl consume > ask | speech / thought verb |
| mormon 9:31 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp learn > give | advcl learn > made |  |
| mormon 9:35 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp rid > written | advcl rid > written | speech / thought verb |
| mormon 9:6 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis found > cry | advcl found > cry | speech / thought verb |
| moroni 10:31 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis fulfilled > strengthen | advcl fulfilled > strengthen |  |
| moroni 10:32 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp perfect > sufficient | advcl perfect > sufficient |  |
| moroni 1:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp worth > write | advcl worth > write | speech / thought verb |
| moroni 4:3 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl bless > ask | xcomp bless > ask |  |
| moroni 5:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > witness | advcl have > witness |  |
| moroni 6:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp remembered > taken | advcl remembered > taken |  |
| moroni 7:15 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > judge | advcl know > given |  |
| moroni 7:16 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > given | advcl know > given |  |
| moroni 7:22 | to | not purpose -> infinitival | clause relation obl -> advcl | obl minister > sent | advcl minister > sent |  |
| moroni 7:30 | to | not purpose -> infinitival | clause relation obl -> advcl | obl minister > subject | advcl minister > subject |  |
| moroni 7:36 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl saved > thereof | acl saved > man |  |
| moroni 8:8 | not | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp call > came | advcl call > came |  |
| moroni 9:1 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp know > write | advcl know > write | speech / thought verb |
| mosiah 10:10 | to | not purpose -> infinitival | clause relation acl -> advcl | acl battle > strength | advcl battle > go |  |
| mosiah 10:19 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp battle > go | advcl battle > go |  |
| mosiah 11:28 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl stir > things | advcl stir > said | speech / thought verb |
| mosiah 11:28 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis slay > command | advcl slay > bring |  |
| mosiah 11:29 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl take > sought | xcomp take > sought |  |
| mosiah 11:4 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp support > take | advcl support > take |  |
| mosiah 12:18 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp question > Bring | advcl question > Bring |  |
| mosiah 12:19 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp cross > question | advcl cross > question |  |
| mosiah 12:8 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp discover > do | advcl discover > do |  |
| mosiah 13:20 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis long > Honor | advcl long > Honor |  |
| mosiah 15:13 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp prophesy > opened | advcl prophesy > opened |  |
| mosiah 15:23 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp dwell > raised | advcl dwell > raised |  |
| mosiah 16:2 | cause | infinitival -> not purpose | clause relation advcl -> conj | advcl howl > have | conj have > cast |  |
| mosiah 17:12 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slain > delivered | advcl slain > delivered |  |
| mosiah 17:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp slay > sent | advcl slay > sent |  |
| mosiah 18:22 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl preach > commanded | xcomp preach > commanded |  |
| mosiah 18:25 | and | infinitival -> not purpose | clause relation advcl -> conj | advcl assemble > worship | conj assemble > teach |  |
| mosiah 18:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pass > brought | xcomp pass > brought |  |
| mosiah 18:31 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > done | advcl come > done |  |
| mosiah 18:3 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > taught | advcl come > taught | speech / thought verb |
| mosiah 18:8 | that | not purpose -> finite | clause relation parataxis -> advcl | parataxis light > bear | advcl light > bear |  |
| mosiah 18:9 | that | not purpose -> finite | clause relation conj -> advcl | conj redeemed > willing | advcl redeemed > willing |  |
| mosiah 1:10 | and | finite -> not purpose | clause relation advcl -> conj | advcl gathered > make | conj people > people |  |
| mosiah 1:10 | that | not purpose -> finite | other | advcl gathered > make | advcl gathered > make |  |
| mosiah 1:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp distinguished > give | advcl distinguished > give |  |
| mosiah 1:18 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp gather > proclaimed | advcl gather > proclaimed | speech / thought verb |
| mosiah 1:5 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp read > things | advcl read > kept |  |
| mosiah 20:14 | that | not purpose -> finite | clause relation advcl:relcl -> advcl | advcl:relcl see > hither | advcl see > bring |  |
| mosiah 20:19 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp tell > tell | advcl tell > tell | speech / thought verb |
| mosiah 21:11 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl anger > stir | obl anger > stir |  |
| mosiah 21:11 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > went | obl battle > went |  |
| mosiah 21:15 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl deliver > see | xcomp deliver > fit |  |
| mosiah 21:20 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp means > caused | advcl take > watch |  |
| mosiah 21:21 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp punish > take | advcl punish > take |  |
| mosiah 21:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp fulfilled > done | advcl fulfilled > done |  |
| mosiah 21:6 | to | infinitival -> not purpose | clause relation advcl -> obl | advcl battle > go | obl battle > go |  |
| mosiah 22:1 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > did | advcl have > did |  |
| mosiah 22:6 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp drive > send | advcl drive > gather |  |
| mosiah 24:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp stand > do | advcl stand > do |  |
| mosiah 24:19 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl come > caused | xcomp come > caused |  |
| mosiah 25:19 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl ordain > gave | acl ordain > power |  |
| mosiah 26:33 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp have > wrote | advcl have > wrote | speech / thought verb |
| mosiah 26:37 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl have > began | xcomp have > began |  |
| mosiah 26:39 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl pray > commanded | xcomp pray > commanded |  |
| mosiah 27:14 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp convince > come | advcl convince > come |  |
| mosiah 27:14 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp answered > convince | advcl answered > come |  |
| mosiah 27:21 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp witness > gathered | advcl witness > gathered |  |
| mosiah 27:22 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp speak > pray | advcl speak > open |  |
| mosiah 27:28 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl snatch > seen | xcomp snatch > fit |  |
| mosiah 27:31 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp judged > stand | advcl judged > stand |  |
| mosiah 27:32 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl teach > began | xcomp teach > began |  |
| mosiah 27:33 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl keep > exhorting | xcomp keep > exhorting |  |
| mosiah 28:12 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl know > desirous | xcomp know > desirous |  |
| mosiah 28:2 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl rejoice > brought | xcomp rejoice > brought |  |
| mosiah 28:2 | that | finite -> not purpose | clause relation advcl -> conj | advcl become > cure | conj become > brought |  |
| mosiah 28:4 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl spare > fit | xcomp spare > fit |  |
| mosiah 29:16 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl rule > have | acl rule > king |  |
| mosiah 29:39 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl judge > cast | acl judge > judges |  |
| mosiah 2:14 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl serve > hands | advcl serve > labored |  |
| mosiah 2:15 | that | not purpose -> finite | clause relation acl -> advcl | acl accuse > things | advcl accuse > tell | speech / thought verb |
| mosiah 2:15 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl know > things | advcl know > tell | speech / thought verb |
| mosiah 2:17 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl learn > things | advcl learn > tell | speech / thought verb |
| mosiah 2:21 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp live > say | advcl live > lending |  |
| mosiah 2:27 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp found > caused | advcl found > caused | result / degree |
| mosiah 2:28 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp rid > caused | advcl rid > caused |  |
| mosiah 2:28 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp go > caused | advcl go > caused |  |
| mosiah 2:29 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp declare > caused | advcl declare > caused |  |
| mosiah 2:32 | lest | not purpose -> finite | clause relation reparandum -> advcl | reparandum beware > arise | advcl arise > beware |  |
| mosiah 2:9 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl hear > ears | advcl hear > open |  |
| mosiah 3:10 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp judge > standeth | advcl judge > standeth |  |
| mosiah 3:10 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > done | advcl come > done |  |
| mosiah 3:13 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp receive > declare | advcl receive > declare | speech / thought verb |
| mosiah 3:3 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp declare > come | advcl declare > come |  |
| mosiah 3:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp rejoice > declare | advcl rejoice > declare | speech / thought verb |
| mosiah 3:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp filled > declare | advcl filled > declare | speech / thought verb |
| mosiah 3:9 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp come > cometh | advcl come > cometh |  |
| mosiah 4:17 | that | not purpose -> finite | clause relation acl -> advcl | acl suffer > substance | advcl suffer > impart |  |
| mosiah 4:26 | that | not purpose -> finite | clause relation root -> advcl | root walk > ROOT | advcl walk > retaining |  |
| mosiah 4:2 | that | not purpose -> finite | clause relation acl -> advcl | acl receive > blood | advcl receive > apply |  |
| mosiah 4:4 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp hear > call | advcl hear > call | speech / thought verb |
| mosiah 6:1 | to | infinitival -> not purpose | clause relation advcl -> acl | advcl keep > entered | acl keep > covenant |  |
| mosiah 7:11 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp inquire > preserved | advcl inquire > suffered |  |
| mosiah 7:19 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp perish > fed | advcl perish > fed |  |
| mosiah 8:6 | to | not purpose -> infinitival | clause relation xcomp -> advcl | xcomp know > inquired | advcl know > inquired |  |
| mosiah 9:10 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl possess > land | advcl possess > yielded |  |
| mosiah 9:11 | lest | not purpose -> finite | clause relation ccomp -> advcl | ccomp means > came | advcl wax > uneasy |  |
| mosiah 9:1 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl spy > Lamanites | advcl spy > sent |  |
| mosiah 9:3 | to | infinitival -> not purpose | clause relation advcl -> xcomp | advcl inherit > zealous | xcomp inherit > zealous |  |
| mosiah 9:5 | and | finite -> not purpose | clause relation advcl -> conj | advcl know > went | conj know > know |  |
| mosiah 9:7 | that | not purpose -> finite | clause relation acl:relcl -> advcl | acl:relcl possess > land | advcl possess > went |  |
| words-of-mormon 1:2 | that | not purpose -> finite | clause relation ccomp -> advcl | ccomp write > grant | advcl write > survive |  |
| words-of-mormon 1:2 | that | not purpose -> finite | clause relation conj -> advcl | conj profit > write | advcl profit > write | speech / thought verb |

## Reading (2026-12-05)

- **560 of the 584 changes are the clause head's own relation** (the other 24: a governor moved, an opener relabelled, a subject or modal gained or lost) - the audit relabelled the clause; the detector follows the label. None is the detector reading a label wrongly: where the label changed, the site's class follows the corrected label.
- **not purpose -> finite (307): the old parse mislabelled trailing *that* + *may / might* clauses.** ccomp -> advcl 192, acl:relcl -> advcl 32, conj -> advcl 23, parataxis -> advcl 20, acl -> advcl 13, root -> advcl 9. The governors are action verbs (*do / did / done* 30, *give / given* 15, *go* 6, *caused* 6, *come* 10, *prepare(d)* 7, *labored* 4, *sent* 3 …): "he did this that they might …" - purpose, so these are parse facts, the audit right.
- **Flag, speech / thought verb (42):** the governor is in the engine's SAYKNOW / SPEECH_VERBS. Most have an object, so the *that*-clause is no content of the verb: "I write these things that ye may know", "I have told you these things that ye might learn" - purpose. A few may be content clauses the audit relabelled advcl (Alma 30:54 "besought … that the curse might be taken"); they want a reader, not a count.
- **Flag, result / degree (4): a detector class.** A *so / such / insomuch … that* result clause with *may / might* is counted as purpose (Alma 37:46, Enos 1:13, Ether 1:38, Mosiah 2:27). The detector (`purpose_length_measure.sites`) does not exclude a *that*-clause licensed by a degree word; that is the detector's, not the parse's.
- **infinitival -> not purpose (188): complements and noun complements the old parse called advcl.** advcl -> xcomp 111 (*began to, commanded to*), -> acl 43 (*power to*), -> obl 10, -> conj 9, -> csubj 8. Parse facts.
- **finite -> not purpose (22)** and **not purpose -> infinitival (67)**: the same kind of relabelling, smaller (advcl -> conj 13; xcomp -> advcl 37, acl -> advcl 9).
