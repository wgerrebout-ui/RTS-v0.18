"""Scénettes en jeu (Python pur, sans Kivy) : un petit scénario de commandes joué sur le terrain, avec caméra, mouvements,
effets, sons, fondus, légendes et dialogues. L'interface (main.py) dessine ce que le lecteur décrit.

Commandes (tuples) :
  ('wait', s)                       attendre
  ('say', qui, texte)               dialogue (bloque jusqu'au toucher)
  ('cam', x, s)                     la caméra glisse pour centrer le terrain en x
  ('follow', 'hero' | None)         la caméra suit le héros
  ('fade', cible, s)                fondu au noir (0 = image, 1 = noir)
  ('tint', (r, g, b, a), s)         teinte de l'image (nuit...)
  ('flash', s)                      éclair blanc qui s'estompe
  ('shake', force)                  secousse de l'écran (0 à 1)
  ('bars', cible, s)                bandes noires de cinéma (0 ou 1)
  ('caption', texte, s)             légende au centre
  ('snd', nom, volume) / ('music', nom)
  ('prop', nom, dict | None)        ajoute, modifie ou retire un décor (flames, crown) ; clés : x, glow, follow
  ('glow', nom, cible, s)           fait varier l'intensité d'un décor
  ('place', qui, x) / ('face', qui, sens) / ('move', qui, x, s)   placer, orienter, déplacer le héros ou un figurant
  ('fx', tuple_moteur)              effet du moteur, ex. ('ring', x, 300, 1, 'buff')
  ('ring_hero', rayon, équipe, style)   anneau autour du héros
  ('spawn', équipe, type, x, nom)   figurant (unité immobile)
  ('clear_units',)                  retire les unités du terrain (le héros reste)
  ('end',)                          fin de la scène
"""
import corridor as C


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Tween:
    def __init__(self, a, b, d):
        self.a, self.b, self.d, self.t, self.v = a, b, max(1e-6, d), 0.0, a

    def step(self, dt):
        self.t = min(self.d, self.t + dt)
        self.v = self.a + (self.b - self.a) * ease(self.t / self.d)
        return self.v


class SceneRunner:
    def __init__(self, cmds, g, view_w, cam):
        self.cmds, self.g, self.view_w = list(cmds), g, view_w
        self.i = 0
        self.wait = 0.0
        self.say = None                 # (qui, texte) en attente d'être affiché
        self.waiting_say = False
        self.done = False
        self.cam = cam
        self.cam_tw = None
        self.follow = None
        self.fade = 0.0
        self.fade_tw = None
        self.tint = [0.0, 0.0, 0.0, 0.0]
        self.tint_tw = None
        self.flash = 0.0
        self.shake = 0.0
        self.bars = 0.0
        self.bars_tw = None
        self.caption = None             # [texte, durée, âge]
        self.props = {}
        self.glow_tw = {}
        self.moves = []                 # [acteur, x0, x1, durée, âge]
        self.actors = {}
        self._fx, self._snd = [], []
        self.music = None
        self.t = 0.0

    # -- sorties pour l'interface
    def take_fx(self):
        out, self._fx = self._fx, []
        return out

    def take_snd(self):
        out, self._snd = self._snd, []
        return out

    def take_say(self):
        s, self.say = self.say, None
        return s

    def say_done(self):
        self.waiting_say = False

    def skip(self):
        """Saute la fin de la scène : tout est remis à zéro, l'image finit au noir comme si elle s'était déroulée."""
        self.done = True
        self.fade, self.flash, self.say, self.waiting_say = 1.0, 0.0, None, False

    # -- acteurs
    def actor(self, who):
        return self.g.heroes[0] if who == 'hero' else self.actors.get(who)

    def _clamp_cam(self, x):
        return max(-60.0, min(C.LENGTH - self.view_w + 60.0, x))

    # -- boucle
    def update(self, dt):
        if self.done:
            return
        self.t += dt
        self.flash = max(0.0, self.flash - dt * 1.4)
        self.shake = max(0.0, self.shake - dt * 1.2)
        if self.fade_tw:
            self.fade = self.fade_tw.step(dt)
        if self.bars_tw:
            self.bars = self.bars_tw.step(dt)
        if self.tint_tw:
            self.tint = [tw.step(dt) for tw in self.tint_tw]
        if self.caption:
            self.caption[2] += dt
            if self.caption[2] > self.caption[1]:
                self.caption = None
        for name, tw in list(self.glow_tw.items()):
            if name in self.props:
                self.props[name]['glow'] = tw.step(dt)
        for mv in list(self.moves):
            who, x0, x1, d, age = mv
            mv[4] = age = min(d, age + dt)
            a = self.actor(who)
            if a is not None:
                a.x = x0 + (x1 - x0) * ease(age / d)
                a.face = 1 if x1 >= x0 else -1
                a.moving = age < d
            if age >= d:
                self.moves.remove(mv)
        for p in self.props.values():
            if p.get('follow'):
                a = self.actor(p['follow'])
                if a is not None:
                    p['x'] = a.x
        # caméra
        if self.cam_tw:
            self.cam = self.cam_tw.step(dt)
            if self.cam_tw.t >= self.cam_tw.d:
                self.cam_tw = None
        elif self.follow:
            h = self.actor(self.follow)
            target = self._clamp_cam(h.x - self.view_w / 2 + h.face * self.view_w * 0.08)
            self.cam += (target - self.cam) * min(1.0, dt * 3.0)
        # commandes
        if self.wait > 0:
            self.wait -= dt
        while not self.done and self.wait <= 0 and not self.waiting_say and self.i < len(self.cmds):
            self._run(self.cmds[self.i])
            self.i += 1
        if self.i >= len(self.cmds) and self.wait <= 0 and not self.waiting_say and not self.moves:
            self.done = True

    def _run(self, c):
        k = c[0]
        if k == 'wait':
            self.wait = c[1]
        elif k == 'say':
            self.say, self.waiting_say = (c[1], c[2]), True
        elif k == 'cam':
            self.follow = None
            self.cam_tw = Tween(self.cam, self._clamp_cam(c[1] - self.view_w / 2), c[2])
        elif k == 'follow':
            self.follow = c[1]
            self.cam_tw = None
        elif k == 'fade':
            self.fade_tw = Tween(self.fade, c[1], c[2])
        elif k == 'tint':
            self.tint_tw = [Tween(a, b, c[2]) for a, b in zip(self.tint, c[1])]
        elif k == 'flash':
            self.flash = c[1]
        elif k == 'shake':
            self.shake = max(self.shake, c[1])
        elif k == 'bars':
            self.bars_tw = Tween(self.bars, c[1], c[2])
        elif k == 'caption':
            self.caption = [c[1], c[2], 0.0]
        elif k == 'snd':
            self._snd.append((c[1], c[2] if len(c) > 2 else 0.6))
        elif k == 'music':
            self.music = c[1]
        elif k == 'prop':
            if c[2] is None:
                self.props.pop(c[1], None)
                self.glow_tw.pop(c[1], None)
            else:
                p = self.props.setdefault(c[1], dict(x=0.0, glow=0.0, follow=None))
                p.update(c[2])
        elif k == 'glow':
            if c[1] in self.props:
                self.glow_tw[c[1]] = Tween(self.props[c[1]]['glow'], c[2], c[3])
        elif k == 'place':
            a = self.actor(c[1])
            if a is not None:
                a.x = float(c[2])
                a.moving = False
                if hasattr(a, 'dead'):
                    a.dead = False
                if a.hp <= 0:
                    a.hp = a.maxhp
        elif k == 'face':
            a = self.actor(c[1])
            if a is not None:
                a.face = c[2]
        elif k == 'move':
            a = self.actor(c[1])
            if a is not None:
                self.moves.append([c[1], a.x, float(c[2]), max(0.01, c[3]), 0.0])
        elif k == 'fx':
            self._fx.append(c[1])
        elif k == 'ring_hero':
            self._fx.append(('ring', self.g.heroes[0].x, c[1], c[2], c[3]))
        elif k == 'spawn':
            self.g.spawn_at(c[1], [c[2]], c[3])
            u = self.g.units[-1]
            u.hp = u.st['hp']
            self.actors[c[4] if len(c) > 4 else 'f%d' % len(self.actors)] = u
            self._fx.append(('ring', c[3], 60, c[1], 'buff'))
        elif k == 'clear_units':
            self.g.units = []
            self.g.mobs = []
            self.actors = {}
        elif k == 'end':
            self.done = True


# --------------------------------------------------------------------------- les scènes
ENEMY = C.BASE_X[1]

SCENES = {
    # Fin de l'acte I : Val-Clair brûle, Aurèle prend la Couronne au tombeau des rois.
    'couronne': [
        ('music', 'music_story'), ('bars', 1.0, 0.8),
        ('cam', ENEMY - 120, 2.2),
        ('prop', 'flames', dict(x=ENEMY, glow=0.0)), ('glow', 'flames', 1.0, 1.6),
        ('shake', 0.6), ('snd', 'sfx_base_destroyed', 0.9), ('wait', 2.6),
        ('say', 'Aurèle', "Val-Clair est en cendres. Plus personne ne souffrira de la fièvre."),
        ('say', 'Chroniqueur', "Personne n'avait demandé aux survivants ce qu'ils voulaient. Cette nuit-là, Aurèle prit la route du tombeau, seul."),
        ('fade', 1.0, 1.0), ('wait', 1.4),
        ('prop', 'flames', None), ('clear_units',), ('tint', (0.04, 0.07, 0.28, 0.42), 0.01),
        ('place', 'hero', 820), ('face', 'hero', 1), ('cam', 1020, 0.01),
        ('prop', 'crown', dict(x=1260, glow=0.35, follow=None)), ('caption', 'Le tombeau des premiers rois', 3.2),
        ('fade', 0.0, 1.4), ('wait', 1.8),
        ('follow', 'hero'), ('move', 'hero', 1190, 5.5), ('wait', 5.8),
        ('say', 'La Couronne', "Tu as fait ce qu'il fallait, prince. Viens. Je peux faire bien plus."),
        ('say', 'Aurèle', "Alors donne-moi la force d'en finir."),
        ('glow', 'crown', 1.0, 1.5), ('wait', 1.7),
        ('prop', 'crown', dict(follow='hero')), ('flash', 1.0), ('shake', 1.0), ('snd', 'sfx_base_destroyed', 1.0),
        ('ring_hero', 420, 1, 'buff'), ('wait', 0.5), ('ring_hero', 300, 1, 'buff'), ('wait', 1.0),
        ('say', 'Chroniqueur', "Il posa la Couronne sur son front. Elle était chaude. Alors, tous les morts du royaume ouvrirent les yeux."),
        ('spawn', 1, 'soldier', 1500, 'a'), ('wait', 0.4), ('spawn', 1, 'archer', 1640, 'b'), ('wait', 0.4),
        ('spawn', 1, 'soldier', 1380, 'c'), ('wait', 0.4), ('spawn', 1, 'knight', 1760, 'd'), ('wait', 1.4),
        ('bars', 0.0, 0.8), ('fade', 1.0, 1.8), ('wait', 2.0), ('end',),
    ],
}
