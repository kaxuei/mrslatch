"""Checks a script before anyone pays for the voice.
python3 script_check.py ideas/my_script.md          FAIL has to be fixed. LOOK is for your own judgement
The form it reads is in references/story.md, "The script"."""
import re
import sys

NEED = {'at risk': 'who can get hurt, by name or by "you"', 'rule': 'the one sentence everything hangs on', 'someone will argue': 'the honest question people will fight about', 'we made up': 'what is only ours. Write "nothing" if so'}
USED = ['imagine', 'did you know', 'little did', 'what if i told', 'you won\'t believe', 'now you know too', 'now you do', 'here\'s the thing', 'mind-blowing', 'shocking', 'game changer', 'wait for it', 'like and', 'follow for', 'part 2', 'smash']
CARE = ['blood', 'suicid', 'corpse', 'gore', 'naked', 'sexual', 'rape', 'torture', 'mutilat', 'kill yourself', 'hanged', 'self-harm']
SMALL = set('a an and are as at be but by can did do does for from had has have he her here him his how i if in into is it its just like more most my never no not nobody now of on one only or our out over she so some something still than that the their them then there they this three to too two up us was we were what when where which who why will with you your very every everybody said says know knows get got'.split())
PAUSE, SPEED = .55, 2.9          # her usual silence between lines, and her words a second while she talks (measured on episodes 2 to 8)


def parse(md):
    f, lines = {}, []
    for l in md.splitlines():
        m = re.match(r'\s*[-*]\s*\**([A-Za-z ]+?)\**\s*:\s*(.*)', l)
        if m and not lines:
            f[m.group(1).strip().lower()] = m.group(2).strip()
        m = re.match(r'\s*\|\s*(\d+)\s*\|(.*)\|(.*)\|\s*$', l)
        if m:
            lines.append((m.group(2).strip(), m.group(3).strip()))
    return f, lines


def stems(s):
    w = [re.sub(r"[^a-z]", '', x) for x in s.lower().replace('’', "'").split()]
    return {re.sub(r'(ing|ed|es|s)$', '', x) for x in w if x and x not in SMALL and len(x) > 2}


def clock(lines):
    """about when each line ends"""
    t, out = 0., []
    for a, _ in lines:
        t += len(a.split()) / SPEED + (PAUSE if out else .1)
        out.append(t)
    return out


def check(f, lines):
    R = []
    add = lambda ok, name, why: R.append((ok, name, why))
    if not lines:
        return [(False, 'form', 'no table found: | 1 | what she says | what we see |')]
    say = [a for a, _ in lines]
    n = [len(a.split()) for a in say]
    ends = clock(lines)
    add(n[0] <= 9, 'first line', f'{n[0]} words, at most 9')
    tw = f.get('twist', '')
    k = int(re.search(r'\d+', tw).group()) if re.search(r'\d+', tw) else 0
    add(0 < k <= len(lines) and ends[k - 1] <= 6.5, 'twist', f'line {k} ends at about second {ends[k - 1]:.1f}, at the latest 6.5' if 0 < k <= len(lines) else 'write "- Twist: 2", the number of the line where the lie falls')
    for key, why in NEED.items():
        v = f.get(key, '')
        empty = not v or key == 'at risk' and re.match(r'(nobody|no one|none|nothing)\b', v.lower())
        add(not empty, key, v if not empty else f'missing: {why}')
    add(130 <= sum(n) <= 160, 'words', f'{sum(n)} words, about {ends[-1] + 2.3:.0f} seconds. Between 130 and 160')
    long = [i + 1 for i, x in enumerate(n) if x > 14]
    add(not long, 'long lines', f'lines {long} have more than 14 words' if long else 'none over 14 words')
    back = stems(say[-1]) & set().union(*[stems(x) for x in say[:3]], stems(f.get('rule', '')))
    add(bool(back), 'echo', f'the last line brings back: {", ".join(sorted(back))}' if back else 'the last line shares no word with the first three or the rule, so the end does not lead back to the start')
    see = [b.lower() for _, b in lines]
    same = [i + 2 for i in range(len(see) - 1) if see[i] == see[i + 1]]
    add(not same, 'same picture', f'lines {same} show the same thing as the line before' if same else 'every line changes the picture')
    low = ' '.join(say).lower().replace('’', "'")
    hit = [p for p in USED if re.search(r'\b' + re.escape(p), low)]
    add(not hit, 'phrases', f'used up: {", ".join(hit)}' if hit else 'none of the used-up phrases')
    care = [p for p in CARE if p in low]
    add(None if care else True, 'fine for teenagers', f'look at: {", ".join(care)}' if care else 'nothing stands out')
    if f.get('kind', '').startswith(('object', 'secret')):
        add(f.get('proof', '').count('http') >= 2, 'proof', 'a true story needs two links you opened')
    return R


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    f, lines = parse(open(argv[0]).read())
    R = check(f, lines)
    for ok, name, why in R:
        print(f"{'PASS' if ok else 'LOOK' if ok is None else 'FAIL'}  {name:20s}{why}")
    print('A machine can count. Whether it is worth telling is for you and the person to judge.')
    return 1 if any(ok is False for ok, _, _ in R) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
