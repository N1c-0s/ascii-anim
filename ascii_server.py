#!/usr/bin/env python3
"""
Mini clone de ascii.live : un serveur qui envoie une animation ASCII en boucle.

Lancer :   python ascii_server.py
Regarder : curl localhost:8000/planete     (ou /donut, /pluie)
Arreter :  Ctrl+C dans la console qui fait le curl

Principe : le serveur garde la connexion ouverte et envoie une image (frame)
apres l'autre. Avant chaque image, il envoie le code ANSI "\033[2J\033[H"
qui efface l'ecran et remet le curseur en haut a gauche. curl affiche tout
au fur et a mesure, ce qui donne l'animation.
"""
import math
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LARGEUR, HAUTEUR = 60, 28
FPS = 15
CLEAR = "\033[2J\033[H"


# ---------- Animation 1 : une planete qui tourne ----------
def terre(lon, lat):
    """Fausse carte : renvoie True s'il y a de la terre a cette position."""
    v = (math.sin(lon * 3) * math.cos(lat * 2)
         + math.sin(lon * 5 + 1.3) * 0.5
         + math.cos(lat * 4 + lon * 2) * 0.4)
    return v > 0.35


def planete(t):
    rotation = t * 0.6
    lignes = []
    for y in range(HAUTEUR):
        ligne = ""
        for x in range(LARGEUR):
            # Les caracteres sont 2x plus hauts que larges -> on corrige
            nx = (x - LARGEUR / 2) / (LARGEUR / 2)
            ny = (y - HAUTEUR / 2) / (HAUTEUR / 2)
            d = nx * nx + ny * ny
            if d > 1:
                ligne += " "
                continue
            nz = math.sqrt(1 - d)
            lat = math.asin(ny)
            lon = math.atan2(nx, nz) + rotation
            lumiere = max(0.0, nx * -0.5 + ny * -0.3 + nz * 0.8)
            if terre(lon, lat):
                ligne += "@%#*+"[min(4, int((1 - lumiere) * 5))]
            else:
                ligne += ".~-: "[min(4, int((1 - lumiere) * 5))]
        lignes.append(ligne)
    return "\n".join(lignes)


# ---------- Animation 2 : le fameux donut qui tourne ----------
def donut(t):
    A, B = t * 1.0, t * 0.5
    sortie = [" "] * (LARGEUR * HAUTEUR)
    zbuf = [0.0] * (LARGEUR * HAUTEUR)
    for j in range(0, 628, 7):
        for i in range(0, 628, 2):
            c, d = math.sin(i / 100), math.cos(j / 100)
            e, f = math.sin(A), math.sin(j / 100)
            g, h = math.cos(A), d + 2
            D = 1 / (c * h * e + f * g + 5)
            l, m, n = math.cos(i / 100), math.cos(B), math.sin(B)
            tt = c * h * g - f * e
            x = int(LARGEUR / 2 + 30 * D * (l * h * m - tt * n))
            y = int(HAUTEUR / 2 + 15 * D * (l * h * n + tt * m))
            o = x + LARGEUR * y
            N = int(8 * ((f * e - c * d * g) * m - c * d * e - f * g - l * d * n))
            if 0 <= y < HAUTEUR and 0 <= x < LARGEUR and D > zbuf[o]:
                zbuf[o] = D
                sortie[o] = ".,-~:;=!*#$@"[max(N, 0)]
    return "\n".join("".join(sortie[k:k + LARGEUR])
                     for k in range(0, len(sortie), LARGEUR))


# ---------- Animation 3 : pluie facon Matrix ----------
_gouttes = [random.randint(-HAUTEUR, 0) for _ in range(LARGEUR)]


def pluie(t):
    grille = [[" "] * LARGEUR for _ in range(HAUTEUR)]
    for x in range(LARGEUR):
        _gouttes[x] += 1
        if _gouttes[x] > HAUTEUR + 8:
            _gouttes[x] = random.randint(-HAUTEUR, 0)
        for k in range(8):
            y = _gouttes[x] - k
            if 0 <= y < HAUTEUR:
                grille[y][x] = random.choice("01#@%01アイウエオカキクケコ$*+=<>")
    return "\n".join("".join(l) for l in grille)


ANIMATIONS = {"planete": planete, "donut": donut, "pluie": pluie}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        nom = self.path.strip("/")
        if nom not in ANIMATIONS:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(("Animations dispo : " + ", ".join(ANIMATIONS)
                              + "\nEx : curl localhost:8000/planete\n").encode())
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        t = 0.0
        try:
            while True:
                frame = CLEAR + ANIMATIONS[nom](t) + "\n"
                self.wfile.write(frame.encode("utf-8"))
                self.wfile.flush()
                time.sleep(1 / FPS)
                t += 1 / FPS
        except (BrokenPipeError, ConnectionResetError):
            pass  # le spectateur a fait Ctrl+C

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Serveur pret : curl localhost:8000/planete  (ou /donut, /pluie)")
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
