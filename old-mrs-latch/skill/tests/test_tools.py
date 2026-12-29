"""Tests for the story, opening, results and sound tools. No project and no internet needed.
python3 tests/test_tools.py"""
import json
import os
import sys
import types
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

DAY = 86400
NOW = 1798089600


def aweme(i, views, fol, days, cap, likes=.1, shares=.01):
    return {'aweme_info': {'aweme_id': str(i), 'desc': cap, 'create_time': NOW - int(days * DAY), 'video': {'duration': 65000},
                           'author': {'unique_id': f'u{i}', 'follower_count': fol},
                           'statistics': {'play_count': views, 'digg_count': int(views * likes), 'comment_count': 5, 'share_count': int(views * shares), 'collect_count': int(views * .012)}}}


def answer(key, rows):
    return {'status': 200, 'body': {'output': {key: rows}}}


class Scout(unittest.TestCase):
    def setUp(self):
        import scout
        self.s = scout

    def test_reads_every_shape_treg_sends(self):
        plain = {'post_id': '9', 'description': 'radium', 'duration_s': 65, 'created_at': '2026-12-20T10:00:00Z', 'author': {'username': 'a', 'followers': 10},
                 'stats': {'plays': 100, 'likes': 10, 'comments': 1, 'shares': 2, 'saves': 3}}
        flat = {'id': '8', 'author': 'b', 'caption': 'radium', 'views': 200, 'likes': 20, 'comments': 1, 'shares': 2, 'saves': 1, 'createdUtc': NOW - DAY, 'durationSeconds': 60, 'authorFollowers': None}
        reel = {'id': '7', 'username': 'c', 'caption': 'radium', 'plays': 300, 'likes': 30, 'comments': 1, 'reshares': 4, 'createdUtc': NOW - DAY, 'durationSeconds': 60}
        r = self.s.rows([answer('videos', [aweme(1, 50, 5, 1, 'radium'), plain, flat]), answer('reels', [reel])])
        self.assertEqual(sorted(x['views'] for x in r), [50, 100, 200, 300])
        self.assertEqual({x['id']: x['shares'] for x in r}['7'], 4)

    def test_same_video_twice_counts_once(self):
        a = answer('videos', [aweme(1, 50, 5, 1, 'x')])
        self.assertEqual(len(self.s.rows([a, a])), 1)

    def test_strong_when_small_accounts_win(self):
        r = self.s.rows([answer('videos', [aweme(1, 2_000_000, 9_000, 20, 'radium girls'), aweme(2, 300_000, 900, 40, 'radium jaw'), aweme(3, 5_000, 90, 60, 'radium')])])
        self.assertEqual(self.s.verdict(r, NOW)['word'], 'STRONG')

    def test_famous_accounts_only_is_not_strong(self):
        r = self.s.rows([answer('videos', [aweme(1, 2_000_000, 5_000_000, 20, 'radium girls'), aweme(2, 5_000, 90, 60, 'radium')])])
        self.assertNotEqual(self.s.verdict(r, NOW)['word'], 'STRONG')

    def test_crowded_when_many_hits_this_fortnight(self):
        r = self.s.rows([answer('videos', [aweme(i, 400_000, 9_000, 3, 'radium') for i in range(6)])])
        self.assertEqual(self.s.verdict(r, NOW)['word'], 'CROWDED')

    def test_thin(self):
        r = self.s.rows([answer('videos', [aweme(1, 900, 9_000, 3, 'radium')])])
        self.assertEqual(self.s.verdict(r, NOW)['word'], 'THIN')

    def test_must_words_drop_other_topics(self):
        r = self.s.rows([answer('videos', [aweme(1, 9e6, 9, 3, 'funny cat'), aweme(2, 900, 9, 3, 'The RADIUM girls')])], must=['radium'])
        self.assertEqual([x['id'] for x in r], ['2'])


GOOD = """# The glowing paint

- Kind: object
- At risk: the factory girls who painted with it
- Twist: 2
- Rule: the paint was sold as harmless
- Someone will argue: whether the company knew
- Proof: https://a.example https://b.example
- We made up: the brush on the table

| | She says | We see |
| --- | --- | --- |
"""


def script(lines, head=GOOD):
    return head + ''.join(f'| {i + 1} | {a} | {b} |\n' for i, (a, b) in enumerate(lines))


BODY = [('This paint made the factory girls glow.', 'A jar. A girl with shining hands.'), ('It was killing them.', 'The glow becomes her bones.')] + [
    (f'The girls wet the brush with their lips, day after day {w}.', f'Picture {i}') for i, w in enumerate('again once then more still now here there soon'.split())] + [
    ('Their hair shone in the street at night.', 'P'), ('The company told them it was safe.', 'Q'), ('The company men wore lead aprons.', 'R'), ('Five of the girls went to court.', 'S'),
    ('They won, and factories everywhere had to change.', 'T'), ('The paint is still glowing.', 'U')]


class Script(unittest.TestCase):
    def setUp(self):
        import script_check
        self.c = script_check

    def bad(self, md):
        return {n for ok, n, _ in self.c.check(*self.c.parse(md)) if ok is False}

    def test_good_script_passes(self):
        self.assertEqual(self.bad(script(BODY)), set())

    def test_long_first_line(self):
        self.assertIn('first line', self.bad(script([('Back in the year 1917 there was a factory where girls painted clocks.', 'x')] + BODY[1:])))

    def test_late_twist(self):
        self.assertIn('twist', self.bad(script(BODY, GOOD.replace('Twist: 2', 'Twist: 6'))))

    def test_nobody_at_risk(self):
        self.assertIn('at risk', self.bad(script(BODY, GOOD.replace('- At risk: the factory girls who painted with it\n', ''))))

    def test_nobody_is_not_somebody_at_risk(self):
        self.assertIn('at risk', self.bad(script(BODY, GOOD.replace('At risk: the factory girls who painted with it', 'At risk: nobody'))))

    def test_too_few_words(self):
        self.assertIn('words', self.bad(script(BODY[:9] + BODY[-1:])))

    def test_last_line_must_bring_something_back(self):
        self.assertIn('echo', self.bad(script(BODY[:-1] + [('Nobody knows why.', 'x')])))

    def test_same_picture_twice(self):
        self.assertIn('same picture', self.bad(script(BODY[:3] + [(BODY[3][0], BODY[2][1])] + BODY[4:])))

    def test_used_up_phrases(self):
        self.assertIn('phrases', self.bad(script(BODY[:4] + [('Imagine the girls in that dark factory room.', 'z')] + BODY[5:])))


class Fake:
    """a story file in miniature"""
    def __init__(self, first=0., gap=.5, lamp_from=0., view=True):
        self.V, self.E, t = [], [], .1
        for _ in range(20):
            self.V.append(t)
            self.E.append(t + 2.5)
            t += 2.5 + gap
        self.TWIST = 1
        self.END = self.E[-1] + 2.3
        self.CUT = [0, 20., self.END]
        S = lambda v: types.SimpleNamespace(pose=lambda t: '%d' % int(max(0, t - first) * 2 + (t > first)), state=lambda t: ('a', int(max(0, t - first) * 2 + (t > first))), **({'view': 1} if v else {}))
        self.SC = [S(False), S(view)]
        self.lx = lambda t: -1.2 + 2.4 * max(0, 1 - max(0, t - lamp_from) / .6) if t >= lamp_from else 1.2


class Opening(unittest.TestCase):
    def setUp(self):
        import opening
        self.o = opening

    def bad(self, m):
        return {n for ok, n, _ in self.o.check(m) if ok is False}

    def test_good_opening_passes(self):
        self.assertEqual(self.bad(Fake()), set())

    def test_still_start_fails(self):
        self.assertIn('first movement', self.bad(Fake(first=3., lamp_from=3.)))

    def test_late_twist_fails(self):
        m = Fake()
        m.TWIST = 2
        self.assertIn('twist', self.bad(m))

    def test_missing_twist_fails_with_help(self):
        m = Fake()
        del m.TWIST
        self.assertIn('twist', self.bad(m))

    def test_long_silences_fail(self):
        self.assertIn('silence', self.bad(Fake(gap=2.4)))

    def test_camera_that_slides_past_the_edge_fails(self):
        m = Fake()
        m.SC[0].cam = ((.20, 1.05), (-.12, .10), (.02, .05))
        self.assertIn('edges', self.bad(m))
        m.SC[0].cam = ((.50, 1.05), (-.05, .06), (.02, .05))
        self.assertNotIn('edges', self.bad(m))

    def test_no_close_up_is_only_a_note(self):
        r = {n: ok for ok, n, _ in self.o.check(Fake(view=False))}
        self.assertIsNone(r['close-ups'])


class Results(unittest.TestCase):
    def setUp(self):
        import results
        self.r = results

    def vid(self, i, views, days, hour=12, **k):
        t = (NOW // DAY - days) * DAY + hour * 3600
        return dict({'id': str(i), 'app': 'tiktok', 'views': views, 'likes': views // 10, 'comments': 1, 'shares': views // 100, 'saves': views // 100, 'time': t, 'caption': 'c'}, **k)

    def test_new_numbers_replace_old_ones_and_tags_stay(self):
        L = self.r.merge({}, [self.vid(1, 100, 3)], NOW)
        L['tiktok:1']['kind'] = 'object'
        L = self.r.merge(L, [self.vid(1, 900, 3)], NOW + DAY)
        self.assertEqual((L['tiktok:1']['views'], L['tiktok:1']['kind'], len(L['tiktok:1']['history'])), (900, 'object', 2))

    def test_answer_without_a_day_keeps_the_day_we_know(self):
        L = self.r.merge({}, [self.vid(1, 100, 3)], NOW)
        t = L['tiktok:1']['time']
        L = self.r.merge(L, [dict(self.vid(1, 200, 3), time=0, caption='')], NOW)
        self.assertEqual((L['tiktok:1']['time'], L['tiktok:1']['caption'], L['tiktok:1']['views']), (t, 'c', 200))
        self.assertEqual(self.r.merge({}, [dict(self.vid(2, 5, 1), time=0)], NOW)['tiktok:2']['time'], NOW)

    def test_posting_slot_is_manila_time(self):
        self.assertEqual(self.r.slot(self.vid(1, 1, 1, hour=12)['time']), '8 PM')      # 12:00 UTC
        self.assertEqual(self.r.slot(self.vid(1, 1, 1, hour=15)['time']), '11 PM')
        self.assertEqual(self.r.slot(self.vid(1, 1, 1, hour=23)['time']), '7 AM')
        self.assertEqual(self.r.slot(self.vid(1, 1, 1, hour=5)['time']), 'other')

    def test_no_advice_from_few_videos(self):
        L = self.r.merge({}, [self.vid(i, 100 * i, 4) for i in range(1, 5)], NOW)
        self.assertIn('too early', self.r.report(L, NOW).lower())

    def test_young_videos_do_not_count(self):
        L = self.r.merge({}, [self.vid(i, 100, 0, hour=0) for i in range(12)], NOW)
        self.assertIn('too early', self.r.report(L, NOW).lower())

    def test_names_the_better_kind_once_there_is_enough(self):
        L = self.r.merge({}, [self.vid(i, 50_000 if i % 2 else 500, 5 + i, kind='rule' if i % 2 else 'object') for i in range(12)], NOW)
        t = self.r.report(L, NOW)
        self.assertNotIn('too early', t.lower())
        self.assertIn('rule: middle 50,000', t)


class Ears(unittest.TestCase):
    def setUp(self):
        import ears
        self.e = ears
        self.sr = 48000

    def track(self, at, n=20):
        y = np.random.RandomState(1).randn(n * self.sr) * 1e-3
        for t in at:
            i = int(t * self.sr)
            y[i:i + 2400] += np.random.RandomState(2).randn(2400) * .3 * np.exp(-np.arange(2400) / 500)
        return y

    def test_sound_on_its_frame(self):
        self.assertEqual([c['ok'] for c in self.e.landed(self.track([2., 5.]), self.sr, [(2., 'knock'), (5., 'key')])], [True, True])

    def test_slow_sound_may_start_before_its_loudest_moment(self):
        self.assertTrue(self.e.landed(self.track([2.]), self.sr, [(2.3, 'page', 2.)])[0]['ok'])

    def test_sound_that_is_late(self):
        c = self.e.landed(self.track([2.2]), self.sr, [(2., 'knock')])[0]
        self.assertFalse(c['ok'])
        self.assertAlmostEqual(c['off'], .2, delta=.03)

    def test_hole_without_any_effect(self):
        self.assertAlmostEqual(self.e.holes([1., 2., 9.], 10.)[0], 7., delta=.01)


class Kit(unittest.TestCase):
    def test_every_packed_sound_is_there_and_measured(self):
        A = os.path.join(HERE, '..', 'assets', 'sounds')
        J = json.load(open(os.path.join(A, 'sounds.json')))
        self.assertIn('latch', J)
        self.assertGreater(len(J), 25)
        for n, d in J.items():
            self.assertTrue(os.path.exists(os.path.join(A, d['file'])), n)
            self.assertGreaterEqual(d['peak'], 0, n)
            self.assertTrue(d['what'] and d['source'], n)
        self.assertLessEqual(J['latch']['seconds'], 1.2)


if __name__ == '__main__':
    unittest.main(verbosity=1)
