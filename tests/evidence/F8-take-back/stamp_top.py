"""Put a published stamp at the top of editions/earlier-releases.json: python stamp_top.py <repo> <stamp>"""
import json, sys
repo, stamp = sys.argv[1], sys.argv[2]
p = repo + '/editions/earlier-releases.json'
s = open(p, encoding='utf-8').read()
old = '"stamps": [\n'
assert s.count(old) == 1, 'stamps list not found once'
assert stamp not in json.loads(s)['stamps'], 'already listed'
s = s.replace(old, old + '  "' + stamp + '",\n')
assert json.loads(s)['stamps'][0] == stamp
open(p, 'w', encoding='utf-8', newline='').write(s)
print('top stamp now', stamp)
