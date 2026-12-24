"""Start a new episode with files that already run.
python3 new_episode.py 10 "The clock" red      (red = true story, blue = monster)
Makes ep10.py, ep10mix.py and post/ep10_post.md, and puts realsfx.py (the sounds) in the project. It never writes over a story that is there."""
import os
import sys

import project

if len(sys.argv) != 4 or sys.argv[3] not in ('red', 'blue') or not sys.argv[1].isdigit():
    sys.exit(__doc__)
n, title, color = sys.argv[1:]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
T = {k: open(os.path.join(A, k)).read() for k in ('story.py.txt', 'mix.py.txt', 'post.md.txt')}
P = project.enter()
tag = f'b{n}'
new = {f'ep{n}.py': T['story.py.txt'], f'ep{n}mix.py': T['mix.py.txt'], f'post/ep{n}_post.md': T['post.md.txt']}
there = [f for f in new if os.path.exists(f)]
if there:
    sys.exit('Already there, nothing written: ' + ', '.join(there))
red = color == 'red'
swap = {
    '@@N@@': n, '@@TAG@@': tag, '@@TITLE@@': title,
    '@@LIGHT@@': '{}' if red else 'dict(key=2.60,fill=.33,tint=(.72,.68,.92),ref=1.35)',
    '@@YOU@@': 'from chess6 import you' if red else 'from ep7 import you',
    '@@YOUNOTE@@': 'the viewer gets a keyhole at the end' if red else 'monster story: the viewer gets no keyhole',
    '@@TABLE1@@': 'fdoor' if red else 'fstump', '@@POSE1@@': "'%.2f'%(.9*ss(SW[1],SW[1]+.5,a))" if red else "'%.3f,0,0'%shiver(a-SW[1]-.2,.06)",
    '@@TABLE2@@': 'fstep' if red else 'flant', '@@POSE2@@': "'%.2f,-1.00,-1.00,0.00'%(1.3*(1-ss(V[2]+.2,V[2]+.5,a))**2 if a>V[2]+.2 else -1.)" if red else "'%.3f,%.3f,.6,0'%(shiver(a-SW[2]-.2,.05),shiver(a-SW[2]-.2,.5))",
    '@@LINES@@': ("[('Nobody has ever answered this door.','v8a',3.48,6.32,.30),('It stands in a rich street in London.','v8a',7.12,9.56,.50),\n    ('But the windows are only paint.','v8a',14.45,16.61,1.15),('There is no letterbox,','v8a',17.29,18.73,.80)]" if red else
                  "[('Nobody has ever seen the Hidebehind.','v9a',3.97,7.54,.30),('The lumberjacks knew it was there.','v9a',8.42,10.28,.50),\n    ('You hear something.','v9b',4.09,5.01,1.15),('It is behind a tree.','v9b',7.72,8.76,.80)]"),
    '@@WORDS@@': ("['Nobody has','ever answered','this door.']|['It stands in','a rich street','in London.']|['But the windows','are only paint.']|['There is no','letterbox,']" if red else
                  "['Nobody has','ever seen the','Hidebehind.']|['The lumberjacks','knew it was','there.']|['You hear','something.']|['It is behind','a tree.']"),
    '@@TAGS@@': '#darkhistory #historytok' if red else '#folklore #scarystories', '@@KIND@@': 'object' if red else 'rule',
    '@@KEYS@@': 'State here how many people knew, and how you counted them.' if red else 'No keys: this is a monster story.',
}
W = swap.pop('@@WORDS@@').split('|')
for i, w in enumerate(W):
    swap[f'@@W{i + 1}@@'] = w
for f, s in new.items():
    for a, b in swap.items():
        s = s.replace(a, b)
    assert '@@' not in s, f
    os.makedirs(os.path.dirname(f) or '.', exist_ok=True)
    open(f, 'w').write(s)
with open('realsfx.py', 'w') as f:
    f.write(open(os.path.join(A, 'realsfx.py')).read().replace('@@SKILL@@', os.path.abspath(os.path.join(A, '..'))))
print('made', ', '.join(new), 'in', P)
print(f'It runs as it is, with borrowed lines and people. Look at it: python3 {sys.argv[0]!s}'.replace('new_episode.py', f'look.py ep{n}'))
