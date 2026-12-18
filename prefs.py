"""Réglages du joueur (Python pur) : volumes, vitesse des dialogues, qualité des effets, enregistrés dans un fichier JSON."""
import json
import os

DEFAULTS = dict(music=7, sfx=8, dialog=1, fx_full=True)     # volumes de 0 à 10 ; dialog : 0 lent, 1 normal, 2 rapide
DLG_SPEEDS = (8.0, 13.0, 22.0)                              # mots par seconde


def _clean(key, value):
    if key in ('music', 'sfx'):
        return max(0, min(10, int(value)))
    if key == 'dialog':
        return max(0, min(2, int(value)))
    if key == 'fx_full':
        return bool(value)
    raise KeyError(key)


class Prefs:
    def __init__(self, path):
        self.path = path
        self.d = dict(DEFAULTS)
        self.load()

    def load(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                raw = json.load(f)
            for k in DEFAULTS:
                if k in raw:
                    try:
                        self.d[k] = _clean(k, raw[k])
                    except (ValueError, TypeError):
                        pass
        except Exception:
            pass

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path) or '.', exist_ok=True)
            tmp = self.path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(self.d, f)
            os.replace(tmp, self.path)
        except Exception:
            pass

    def set(self, key, value):
        self.d[key] = _clean(key, value)
        self.save()

    @property
    def music_gain(self):
        return self.d['music'] / 10.0

    @property
    def sfx_gain(self):
        return self.d['sfx'] / 10.0

    @property
    def dialog_wps(self):
        return DLG_SPEEDS[self.d['dialog']]
