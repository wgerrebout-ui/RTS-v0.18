"""Jeu à deux téléphones sur le même réseau local (Python pur, sans Kivy, testable sans appareil).

Principe : l'hôte fait tourner la partie (il est le seul à calculer). L'invité envoie ses commandes (déplacement,
ordres, sorts, achats) et reçoit l'état de la partie ~20 fois par seconde ; entre deux états il prolonge la simulation
localement pour que l'affichage reste fluide. Aucune désynchronisation possible : l'état de l'hôte fait toujours foi.

Réseau : TCP sur PORT pour la partie, UDP en diffusion sur PORT pour que l'invité trouve les parties de l'hôte.
Les états reçus sont décodés avec un « dépickler » restreint : seules les classes du moteur sont acceptées.
"""
import io
import json
import os
import pickle
import select
import socket
import struct
import time
import zlib

import corridor as C

PORT = 47808
PROTO = 1                       # incrémenté quand le format des échanges change
MAX_FRAME = 400000              # taille maximale d'un message reçu (octets)
MAX_STATE = 2000000             # taille maximale d'un état une fois décompressé
SNAP_DT = 0.05                  # un état toutes les 50 ms
INPUT_DT = 0.05
DEAD_AFTER = 6.0                # silence (s) au-delà duquel l'autre téléphone est considéré perdu


# --------------------------------------------------------------------------- états de partie
class SafeUnpickler(pickle.Unpickler):
    """Accepte uniquement les classes du moteur (module corridor), random.Random et quelques types simples."""
    SIMPLE = {('builtins', 'set'), ('builtins', 'frozenset'), ('random', 'Random'),
              ('collections', 'OrderedDict'), ('collections', 'deque')}

    def find_class(self, module, name):
        if (module, name) in self.SIMPLE:
            return super().find_class(module, name)
        if module == 'corridor':
            obj = getattr(C, name, None)
            if isinstance(obj, type) and obj.__module__ == 'corridor':
                return obj
        raise pickle.UnpicklingError('classe refusée : %s.%s' % (module, name))


def encode_state(game, fx):
    return zlib.compress(pickle.dumps((game, list(fx)), protocol=4), 1)


def decode_state(blob):
    """Retourne (Game, liste d'effets) ou lève une exception si le message est invalide."""
    d = zlib.decompressobj()
    raw = d.decompress(blob, MAX_STATE)
    if d.unconsumed_tail:
        raise ValueError('état trop gros')
    game, fx = SafeUnpickler(io.BytesIO(raw)).load()
    if not isinstance(game, C.Game) or not isinstance(fx, list):
        raise ValueError('état invalide')
    return game, fx


# --------------------------------------------------------------------------- commandes de l'invité
def apply_command(g, team, cmd, args):
    """Exécute une commande reçue de l'invité pour son camp. Tout est validé : un message abîmé ne fait rien."""
    try:
        if cmd == 'q' and args[0] in C.KINDS:
            return g.queue_unit(team, args[0], max(1, min(5, int(args[1]))) if len(args) > 1 else 1)
        if cmd == 'b' and args[0] in C.ITEMS:
            return g.buy(team, args[0])
        if cmd == 'u' and 0 <= int(args[0]) < C.INV_SLOTS:
            return g.use_item(team, int(args[0]))
        if cmd == 's' and args[0] in C.STANCES:
            return g.set_stance(team, args[0])
        if cmd == 'l' and 0 <= int(args[0]) < 4:
            return g.learn(team, int(args[0]))
        if cmd == 'c' and 0 <= int(args[0]) < 4:
            return g.cast(team, int(args[0]))
    except Exception:
        pass
    return False


# --------------------------------------------------------------------------- liaison TCP
class Link:
    """Une connexion TCP non bloquante qui échange des messages : 4 octets de taille, 1 octet de type, contenu."""

    def __init__(self, sock):
        sock.setblocking(False)
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self.s = sock
        self.rb = bytearray()
        self.wb = bytearray()
        self.closed = False
        self.t_rx = time.time()
        self.t_tx = 0.0

    def send(self, kind, payload=b''):
        if self.closed:
            return
        if not isinstance(payload, (bytes, bytearray)):
            payload = json.dumps(payload).encode()
        if kind == 'P' and len(self.wb) > 150000:          # liaison saturée : on saute cet état périmé
            return
        self.wb += struct.pack('>IB', len(payload) + 1, ord(kind)) + payload
        self.t_tx = time.time()
        self._flush()

    def _flush(self):
        while self.wb and not self.closed:
            try:
                n = self.s.send(self.wb)
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                self.close()
                return
            del self.wb[:n]

    def poll(self):
        """Lit ce qui est arrivé. Retourne la liste des messages complets [(type, contenu bytes)]."""
        out = []
        if self.closed:
            return out
        self._flush()
        while True:
            try:
                data = self.s.recv(65536)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                self.close()
                break
            if not data:
                self.close()
                break
            self.rb += data
            self.t_rx = time.time()
        while len(self.rb) >= 5:
            size = struct.unpack('>I', bytes(self.rb[:4]))[0]
            if size < 1 or size > MAX_FRAME:
                self.close()
                break
            if len(self.rb) < 4 + size:
                break
            kind = chr(self.rb[4])
            out.append((kind, bytes(self.rb[5:4 + size])))
            del self.rb[:4 + size]
        if not self.closed and time.time() - self.t_rx > DEAD_AFTER:
            self.close()
        return out

    def close(self):
        if not self.closed:
            self.closed = True
            try:
                self.s.close()
            except OSError:
                pass


class Listener:
    def __init__(self, port=PORT):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.s.bind(('', port))
        self.s.listen(1)
        self.s.setblocking(False)
        self.port = self.s.getsockname()[1]

    def accept(self):
        try:
            c, _addr = self.s.accept()
            return Link(c)
        except (BlockingIOError, InterruptedError):
            return None
        except OSError:
            return None

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass


class Connector:
    """Connexion sortante non bloquante : poll() retourne un Link une fois connecté, sinon None (voir .err)."""

    def __init__(self, ip, port=PORT):
        self.err = None
        self.t0 = time.time()
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.setblocking(False)
        try:
            self.s.connect((ip, port))
        except (BlockingIOError, InterruptedError):
            pass
        except OSError as e:
            self.err = e.strerror or str(e)

    def poll(self):
        if self.err:
            return None
        try:
            _r, w, x = select.select([], [self.s], [self.s], 0)
        except (OSError, ValueError):
            self.err = 'réseau indisponible'
            return None
        if w or x:
            e = self.s.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
            if e:
                self.err = os.strerror(e)
                return None
            return Link(self.s)
        if time.time() - self.t0 > 6.0:
            self.err = 'délai dépassé'
        return None

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass


# --------------------------------------------------------------------------- découverte des parties
def local_ips():
    """Adresses IPv4 probables de ce téléphone sur le réseau local (la première est la plus plausible)."""
    found = []
    for target in (('10.255.255.255', 1), ('192.168.255.255', 1), ('8.8.8.8', 80)):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(target)
            ip = s.getsockname()[0]
            s.close()
            if ip and not ip.startswith('127.') and ip not in found:
                found.append(ip)
        except OSError:
            pass
    try:
        ip = socket.gethostbyname(socket.gethostname())
        if ip and not ip.startswith('127.') and ip not in found:
            found.append(ip)
    except OSError:
        pass
    return found


class Beacon:
    """L'hôte annonce sa partie en diffusion UDP, une fois par seconde."""

    def __init__(self, name, tcp_port=PORT, port=PORT, extra_targets=()):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.s.setblocking(False)
        self.msg = json.dumps(dict(g='cdr', v=PROTO, name=name, port=tcp_port)).encode()
        self.port = port
        self.targets = ['255.255.255.255'] + [ip.rsplit('.', 1)[0] + '.255' for ip in local_ips()] + list(extra_targets)
        self.t = 0.0

    def tick(self, dt):
        self.t -= dt
        if self.t > 0:
            return
        self.t = 1.0
        for tgt in self.targets:
            try:
                self.s.sendto(self.msg, (tgt, self.port))
            except OSError:
                pass

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass


class Finder:
    """L'invité écoute les annonces et tient la liste des parties vues ces 4 dernières secondes."""

    def __init__(self, port=PORT):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        except (AttributeError, OSError):
            pass
        self.s.bind(('', port))
        self.s.setblocking(False)
        self.seen = {}

    def tick(self):
        for _ in range(20):
            try:
                data, (ip, _p) = self.s.recvfrom(1024)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                break
            try:
                d = json.loads(data.decode())
                if d.get('g') == 'cdr' and d.get('v') == PROTO:
                    self.seen[ip] = (str(d.get('name', '?'))[:20], int(d.get('port', PORT)), time.time())
            except Exception:
                pass

    def hosts(self):
        now = time.time()
        return [(ip, v[0], v[1]) for ip, v in sorted(self.seen.items()) if now - v[2] < 4.0]

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass


# --------------------------------------------------------------------------- session
class Session:
    """Un côté de la partie en réseau. role = 'host' ou 'guest'. L'interface appelle pump() à chaque image."""

    def __init__(self, role, link):
        self.role = role
        self.link = link
        self.peer = None            # message d'accueil de l'autre : dict(v, pick=[fac, hero], name)
        self.cmds = []              # hôte : commandes reçues de l'invité
        self.inp = (0.0, False, 0.0)  # hôte : dernier déplacement de l'invité
        self.snap = None            # invité : dernier état reçu (le plus récent seul est gardé)
        self.reply = None           # invité : réponse de l'hôte à la demande de connexion
        self.bye = False
        self.lost = None            # texte si la liaison est perdue
        self.winner = None
        self.pending_fx = []        # hôte : effets à joindre au prochain état
        self.t_snap = 0.0
        self.t_inp = 0.0
        self.last_inp = None
        self.t_ka = 0.0
        self.t_ping = 0.0
        self.rtt = None             # invité : durée d'un aller-retour avec l'hôte (ms, lissée)
        self.peer_rtt = None        # hôte : la même mesure, rapportée par l'invité
        self.rematch_me = False     # revanche demandée par ce téléphone
        self.rematch_peer = False   # revanche demandée par l'autre
        self.go = False             # invité : l'hôte a lancé la revanche

    def pump(self, dt=0.0):
        for kind, data in self.link.poll():
            try:
                if kind == 'P' and self.role == 'guest':
                    self.snap = data
                elif kind == 'I' and self.role == 'host':
                    mv, at, my = json.loads(data.decode())
                    self.inp = (max(-1.0, min(1.0, float(mv))), bool(at), max(-1.0, min(1.0, float(my))))
                elif kind == 'C' and self.role == 'host':
                    c = json.loads(data.decode())
                    if len(self.cmds) < 50 and isinstance(c, list) and len(c) == 2:
                        self.cmds.append(c)
                elif kind == 'H':
                    d = json.loads(data.decode())
                    if self.role == 'host':
                        self.peer = d
                    else:
                        self.reply = d
                elif kind == 'T':
                    m = json.loads(data.decode())
                    if m[0] == 'P' and self.role == 'host':             # ping de l'invité : on renvoie l'écho
                        self.link.send('T', ['E', m[1]])
                        if m[2] is not None:
                            self.peer_rtt = float(m[2])
                    elif m[0] == 'E' and self.role == 'guest':
                        ms = max(0.0, (time.time() - float(m[1])) * 1000.0)
                        self.rtt = ms if self.rtt is None else 0.7 * self.rtt + 0.3 * ms
                elif kind == 'R':
                    self.rematch_peer = True
                elif kind == 'S' and self.role == 'guest':
                    self.go = True
                    self.snap = None                                    # les états d'avant la revanche sont périmés
                elif kind == 'X':
                    self.bye = True
            except Exception:
                pass
        self.t_ka -= dt
        if self.t_ka <= 0:
            self.t_ka = 1.0
            self.link.send('K')
        if self.role == 'guest':
            self.t_ping -= dt
            if self.t_ping <= 0 and not self.link.closed:
                self.t_ping = 1.0
                self.link.send('T', ['P', time.time(), self.rtt])
        if self.link.closed and self.lost is None:
            self.lost = ("Connexion perdue. Vérifiez que les deux téléphones sont toujours sur le même Wi-Fi."
                         if not self.bye else "L'adversaire a quitté la partie")
        elif self.bye and self.lost is None:
            self.lost = "L'adversaire a quitté la partie"

    def quality(self):
        """(texte, niveau de 0 à 3, ping en ms ou None) pour l'indicateur de réseau."""
        silence = time.time() - self.link.t_rx
        if self.link.closed or silence > 2.0:
            return 'Connexion instable', 0, None
        rtt = self.rtt if self.role == 'guest' else self.peer_rtt
        if rtt is None:
            return 'Réseau', 2, None
        if rtt < 80:
            return 'Réseau bon', 3, rtt
        if rtt < 200:
            return 'Réseau moyen', 2, rtt
        return 'Réseau lent', 1, rtt

    def request_rematch(self):
        self.rematch_me = True
        self.link.send('R')

    def start_rematch(self):
        """Hôte : les deux joueurs veulent rejouer ; prévient l'invité avant d'envoyer le premier état."""
        self.rematch_me = self.rematch_peer = False
        self.link.send('S')

    def reset_rematch(self):
        self.rematch_me = self.rematch_peer = self.go = False

    # -- invité
    def hello(self, pick, name):
        self.link.send('H', dict(v=PROTO, ver=C.VERSION, pick=list(pick), name=name))

    def send_cmd(self, cmd, args):
        self.link.send('C', [cmd, list(args)])

    def send_input(self, move, atk, my, dt):
        self.t_inp -= dt
        cur = (round(move, 2), bool(atk), round(my, 2))
        if cur != self.last_inp or self.t_inp <= 0:
            self.last_inp = cur
            self.t_inp = INPUT_DT * 4
            self.link.send('I', list(cur))

    # -- hôte
    def accept_peer(self, ok, msg=''):
        self.link.send('H', dict(v=PROTO, ok=bool(ok), msg=msg))

    def send_state(self, game, dt):
        self.t_snap += dt
        if self.t_snap >= SNAP_DT:
            self.t_snap = 0.0
            self.link.send('P', encode_state(game, self.pending_fx))
            self.pending_fx = []

    def close(self, polite=True):
        if polite and not self.link.closed:
            self.link.send('X')
        try:
            self.link.s.setblocking(True)
            self.link.s.settimeout(0.3)
            if self.link.wb:
                self.link.s.sendall(bytes(self.link.wb))
        except OSError:
            pass
        self.link.close()
