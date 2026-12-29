"""More people for the streets of the town, so that a crowd is never the same few faces. FOLK: who lives here. POLICE: who looks for you. mourning(k): the same person dressed for a funeral.
Add somebody here and every film can use them. town.people() holds the ones with a part of their own; these are the ones around them."""
import numpy as np

import folk
from folk import A, Part, cloth, loft
from pixel import pal
from robbing_the_bank import Robber
from town import BLACK_, GREY_, people

S = lambda **q: q
HATS = 'helmet', 'straw', 'flat'                               # folk.Person knows peaked, bowler, beanie and scarf
BLUE = pal('0c1430', '16224a', '243668', '3a5290', '6a86c0')
DARK = pal('0a0f1e', '141c34', '20294a', '323f66')
LEATHER = pal('0b0b10', '1c1a22', '3a3640', '7a7480')
BROWN = pal('1c0f0a', '3a2014', '5e3822', '8a5a38')
SNEAKER = pal('8a8a84', 'b8b8b0', 'dcdcd4', 'f0f0ea')
BLOND = pal('8a6a30', 'b89448', 'dcbc6c', 'f0d898', 'fff0c4')
RUST = pal('3a1408', '6a2810', 'a04a1c', 'd07a34', 'f0b070')
SAND = pal('4a2c12', '74481e', 'a06c34', 'cc9a5a', 'ecc890')


class Local(Robber):
    """A person with one of the hats that folk.Person does not have."""
    def wear(self, kind='peaked', colors=BLUE, band=pal('c89a3c')[0], badge=True):
        if kind not in HATS:
            return super().wear(kind, colors, band, badge)

        def paint(w, h):
            q = cloth(colors, 5, .7, .6)(w, h)
            if kind == 'straw':                                # woven, with a ribbon
                q.up = ((q.x + q.y) % 4 < 2) * .7
                q.c = q.c * np.where((q.x // 2 + q.y // 2) % 2, 1, .86)[..., None]
                q.line((q.y > h * .60) & (q.y < h * .88), band, .5)
            elif kind == 'flat':                               # tweed
                q.c = q.c * np.where((q.x // 3 + q.y // 3) % 2, 1, .84)[..., None]
                q.line((q.x % 11 == 0) | (q.y % 9 == 0), colors[-1] * .8, .2)
            else:                                              # a constable's helmet: a silver star in front
                q.line((q.y > h * .84), colors[0] * .7, .3)
                if badge:
                    d = np.hypot(q.x - w / 2, (q.y - h * .62) * .9)
                    q.line(d < 5.4, band * .7, .5, .3)
                    q.line(d < 3.4, np.clip(band * 1.3, 0, 1), .9, .2)
            return q
        edge = lambda w, h: cloth(np.asarray(colors) * (.55 if kind == 'helmet' else .9), 3, .4, .7)(max(w, 3), max(h, 3))
        rows, brim = {'helmet': ([(.446, .016, .018, .006), (.436, .034, .038, .006), (.418, .080, .088, .006), (.376, .122, .134, .006), (.310, .150, .166, .008), (.246, .160, .178, .010), (.236, .160, .178, .010)],
                                 [(.246, .160, .178, .010), (.236, .190, .214, .002), (.228, .190, .216, .000), (.236, .160, .178, .010)]),
                      'straw': ([(.352, .040, .045, .006), (.346, .110, .122, .008), (.312, .146, .162, .010), (.252, .156, .174, .012), (.240, .156, .174, .012)],
                                [(.246, .152, .170, .012), (.234, .226, .240, .012), (.226, .232, .246, .012), (.238, .150, .168, .012)]),
                      'flat': ([(.330, .050, .060, -.010), (.324, .140, .160, -.012), (.296, .176, .204, -.018), (.262, .170, .196, -.010), (.238, .150, .168, .010)], None)}[kind]
        self.fixed['hat'] = loft(rows, 16)
        if kind == 'flat':                                     # it leans to the front
            self.fixed['hat'][..., 2] += self.fixed['hat'][..., 1] * .16
            x = np.linspace(-.120, .120, 9)
            bow = np.sqrt(1 - (x / .150) ** 2)
            self.fixed['peak'] = A([[(p, -.166 * b, .252) for p, b in zip(x, bow)], [(p * 1.02, -.166 * b - .058 * b, .232) for p, b in zip(x, bow)]])
            self.parts['peak'] = Part(f'{self.name}_peak', self.fixed['peak'], edge, False)
        if kind != 'straw':
            self.parts['hat'] = Part(f'{self.name}_hat', self.fixed['hat'], paint, True)
        if brim:
            self.fixed['brim'] = loft(brim, 16)
            if kind == 'straw':                                # worn at the back of the head, so light reaches the face
                for k in ('hat', 'brim'):
                    self.fixed[k][..., 2] -= self.fixed[k][..., 1] * .20
                self.parts['hat'] = Part(f'{self.name}_hat', self.fixed['hat'], paint, True)
            self.parts['brim'] = Part(f'{self.name}_brim', self.fixed['brim'], edge, True, (False, False))


body = lambda q: Local if (q.get('hat') or {}).get('kind') in HATS else Robber      # which class makes this person

FOLK = {
    'postie': S(skin='deep', top='coat', coat=pal('16304a', '24507a', '3a78aa', '6aa4cc', 'a8d0e8'), shirt=pal('8a1c14', 'c03a28', 'e87858'), trousers=pal('1a1c26', '2c303e', '464c5e', '6a7288'), shoes=BROWN, smart=True, hair=BLACK_, locks=folk.swept, beard=True, seed=101,
                hat=S(kind='flat', colors=pal('16304a', '24507a', '3a78aa', '6aa4cc')), body=S(tall=1.05, wide=.94, limb=.94)),
    'baker': S(skin='fair', top='plain', coat=pal('6a5a4c', '958474', 'b8a894', 'd4c6b0', 'e8dcc8'), shirt=pal('8a8070', 'b4a892', 'd8ccb4'), trousers=pal('2c3038', '464c58', '666e7c', '8e98a6'), shoes=LEATHER, smart=True, hair=BLOND, locks=folk.tousled, moustache=True, seed=103,
               hat=S(kind='beanie', colors=pal('8a8070', 'b4a892', 'd8ccb4', 'ece2cc')), body=S(tall=.95, belly=.9, wide=1.14, limb=1.10)),
    'builder': S(skin='warm', top='coat', coat=pal('2c3a10', '4a6018', '76902a', 'a4c044', 'd4e480'), shirt=pal('30343c', '4c525e', '727a88'), trousers=pal('3a2a18', '5c4428', '80623c', 'a88858'), shoes=BROWN, hair=RUST, locks=folk.swept, beard=True, seed=105,
                 hat=S(kind='beanie', colors=pal('2c2e36', '484c58', '6a707e', '949aa8')), body=S(tall=1.08, wide=1.16, chest=.9, limb=1.14)),
    'student': S(skin='deep', top='coat', coat=pal('4a1c3c', '783060', 'a85088', 'd484b0', 'f0b8d4'), shirt=pal('2a3a4a', '46607a', '7090a8'), skirt=.42, trousers=pal('1c1a2a', '302c46', '4a4468', '6c6490'), shoes=SNEAKER, hair=BLACK_, locks=folk.bob, glasses=True, seed=107, body=S(tall=.94, wide=.90, limb=.88)),
    'grandpa': S(skin='fair', top='knit', coat=pal('3a2414', '5e3c22', '865a36', 'b08454', 'd4b088'), shirt=pal('d0c4a8', 'e4dcc4', 'f4eedc'), trousers=pal('2a2c30', '44484e', '646a72', '8a929c'), shoes=BROWN, smart=True, hair=GREY_, locks=folk.bald, glasses=True, moustache=True, age=1, seed=109,
                 hat=S(kind='flat', colors=pal('3c3428', '5c503c', '806f54', 'a89474')), body=S(tall=.92, hunch=16, belly=.6)),
    'lady': S(skin='fair', top='coat', coat=pal('0c3a40', '14585e', '28807e', '5ab0a4', 'a0dcc8'), shirt=pal('b0a088', 'd4c8ac', 'f0e8d0'), skirt=.66, trousers=pal('0c3036', '144a50', '246a6a', '4a9a90'), shoes=pal('4a1420', '7a2434', 'ac4454', 'd87c84'), smart=True, hair=BLOND, locks=folk.long_hair, made_up=True, seed=111,
              hat=S(kind='straw', colors=SAND, band=pal('28807e')[0]), body=S(wide=.96, chest=.7)),
    'gardener': S(skin='deep', top='knit', coat=pal('28301a', '404c28', '5e6e3a', '86985a', 'b4c48c'), shirt=pal('b89c5c', 'd4bc80', 'ecdcac'), trousers=pal('242c40', '38445e', '54648a', '7e90b4'), shoes=pal('14201a', '24382c', '3a5a46', '5c8468'), smart=True, hair=GREY_, locks=folk.swept, beard=True, age=1, seed=113,
                  hat=S(kind='straw', colors=SAND, band=pal('8a2c1c')[0]), body=S(tall=1.02, wide=1.08, belly=.4)),
    'punk': S(skin='fair', top='coat', coat=pal('101016', '1e1e28', '32323e', '50505e', '7c7c8c'), shirt=pal('6a1450', 'a02478', 'd84ca4'), trousers=pal('3a1414', '5c2220', '863834', 'b0605a'), shoes=LEATHER, hair=pal('0c4a3a', '147a5c', '26aa80', '64d8ac', 'b0f4d8'), locks=folk.tousled, seed=115, body=S(tall=1.06, wide=.86, limb=.84)),
    'nurse': S(skin='warm', top='plain', coat=pal('3a5a7c', '587ea2', '80a4c2', 'aac8dc', 'd4e6f0'), shirt=pal('a0a8b0', 'c8d0d6', 'e8eef0'), skirt=.50, trousers=pal('344e6c', '4e7090', '7496b2', 'a0bcd0'), shoes=SNEAKER, smart=True, hair=pal('2a1008', '54240e', '8a441a', 'be6e2e', 'eaa65a'), locks=folk.bun, seed=117,
               body=S(tall=.98, wide=1.06, limb=1.02))}

COP_ = S(top='suit', coat=BLUE, trousers=DARK, shoes=LEATHER, smart=True)
POLICE = {
    'cop3': {**COP_, **S(skin='fair', shirt=pal('5d7090', '8ea2bd', 'bccbdc'), hair=pal('4a2408', '8a4a10', 'c67a1c', 'eea83a', 'ffd880'), locks=folk.tousled, moustache=True, hat=S(kind='peaked'), seed=41, body=S(tall=.90, belly=.8, wide=1.14, limb=1.05))},
    'cop4': {**COP_, **S(skin='fair', shirt=pal('5d7090', '8ea2bd', 'bccbdc'), hair=RUST, locks=folk.bun, glasses=True, made_up=True, skirt=.46, hat=S(kind='bowler', colors=pal('080d20', '101a38', '1c2a50', '30427a')), seed=121, body=S(tall=.96, wide=.90, limb=.88))},
    'cop5': {**COP_, **S(skin='warm', shirt=pal('0a0f1e', '20294a', '4a5a88'), hair=BLACK_, locks=folk.swept, beard=True, hat=S(kind='helmet', colors=pal('0a1024', '141e3e', '223258', '3a4e80'), band=pal('b8c0cc')[0]), seed=123, body=S(tall=1.10, wide=1.14, chest=1., limb=1.10))},
    'cop6': {**COP_, **S(skin='deep', shirt=pal('5d7090', '8ea2bd', 'bccbdc'), hair=GREY_, locks=folk.bald, moustache=True, age=1, hat=S(kind='helmet', colors=pal('0a1024', '141e3e', '223258', '3a4e80'), band=pal('b8c0cc')[0]), seed=125, body=S(tall=.98, wide=.88, limb=.90))}}


def everybody():
    """Main parts, passers-by and police, each under one name."""
    return {**people(), **FOLK, **POLICE}


def mourning(k):
    """The same person in black: face, hair and build stay."""
    q = {**everybody()[k]}
    night = pal('0c0c12', '18171f', '282630', '3e3b48', '5e5a6a')
    q.update(coat=night, trousers=pal('0b0b11', '15141c', '24222c', '383442'), shoes=pal('08080c', '16151c', '2e2b36', '6a6474'), smart=True)
    if q.get('top') == 'coat':
        q['shirt'] = pal('4a4654', '6c6878', '928e9c')
    if q.get('hat'):
        q['hat'] = {**q['hat'], 'colors': night[:4], 'band': pal('4a4654')[0]}
    return q
