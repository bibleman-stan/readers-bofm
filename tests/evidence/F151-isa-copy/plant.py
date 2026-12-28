# F151 plants: take one piece of the change out of reader.html (byte-preserving). py -3 plant.py <reader.html> <name>
import sys
p, k = sys.argv[1], sys.argv[2]
b = open(p, 'rb').read()
P = {
 'no-select-css': (b'  body.isa-copy .isa-note, body.isa-copy .isa-who, body.isa-copy .isa-head, body.isa-copy .isa-intro {\r\n    user-select: text; -webkit-user-select: text; }\r\n', b''),
 'no-press': (b"      if (document.body.classList.contains('isa-copy') !== inNote) document.body.classList.toggle('isa-copy', inNote);\r\n", b''),
 'always-selectable': (b'  body.isa-copy .isa-note, body.isa-copy .isa-who,', b'  .isa-note, body.isa-copy .isa-note, body.isa-copy .isa-who,'),
 'no-self-link': (b'    e.preventDefault();\r\n    handleHash();\r\n', b''),
 'no-note-links': (b"putLinked(s, r[2], r[3]); row.appendChild(s);", b"putRich(s, r[2]); row.appendChild(s);"),
}
old, new = P[k]
assert b.count(old) == 1, k
open(p, 'wb').write(b.replace(old, new)); print('planted', k)
