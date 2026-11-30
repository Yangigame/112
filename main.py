# -*- coding: utf-8 -*-
# Shaxmat (Kivy / APK uchun) - 5 darajali AI + Yurish bahosi + Yutuq ehtimoli + Effektlar

import math
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, Triangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget

START = [
    list("rnbqkbnr"),
    list("pppppppp"),
    list("........"),
    list("........"),
    list("........"),
    list("........"),
    list("PPPPPPPP"),
    list("RNBQKBNR"),
]

VAL = {'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000}
MAT_VAL = {'p': 1, 'n': 3, 'b': 3, 'r': 5, 'q': 9, 'k': 0}
GLYPH = {'k': 'K', 'q': 'Q', 'r': 'R', 'b': 'B', 'n': 'N', 'p': 'P'}
FILES = "abcdefgh"

PST = {
    'p': [
        [0,  0,  0,  0,  0,  0,  0,  0],
        [50, 50, 50, 50, 50, 50, 50, 50],
        [10, 10, 20, 30, 30, 20, 10, 10],
        [5,  5, 10, 25, 25, 10,  5,  5],
        [0,  0,  0, 20, 20,  0,  0,  0],
        [5, -5,-10,  0,  0,-10, -5,  5],
        [5, 10, 10,-20,-20, 10, 10,  5],
        [0,  0,  0,  0,  0,  0,  0,  0]
    ],
    'n': [
        [-50,-40,-30,-30,-30,-30,-40,-50],
        [-40,-20,  0,  0,  0,  0,-20,-40],
        [-30,  0, 10, 15, 15, 10,  0,-30],
        [-30,  5, 15, 20, 20, 15,  5,-30],
        [-30,  0, 15, 20, 20, 15,  0,-30],
        [-30,  5, 10, 15, 15, 10,  5,-30],
        [-40,-20,  0,  5,  5,  0,-20,-40],
        [-50,-40,-30,-30,-30,-30,-40,-50]
    ],
    'b': [
        [-20,-10,-10,-10,-10,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5, 10, 10,  5,  0,-10],
        [-10,  5,  5, 10, 10,  5,  5,-10],
        [-10,  0, 10, 10, 10, 10,  0,-10],
        [-10, 10, 10, 10, 10, 10, 10,-10],
        [-10,  5,  0,  0,  0,  0,  5,-10],
        [-20,-10,-10,-10,-10,-10,-10,-20]
    ],
    'r': [
        [0,  0,  0,  0,  0,  0,  0,  0],
        [5, 10, 10, 10, 10, 10, 10,  5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [-5,  0,  0,  0,  0,  0,  0, -5],
        [0,  0,  0,  5,  5,  0,  0,  0]
    ],
    'q': [
        [-20,-10,-10, -5, -5,-10,-10,-20],
        [-10,  0,  0,  0,  0,  0,  0,-10],
        [-10,  0,  5,  5,  5,  5,  0,-10],
        [-5,  0,  5,  5,  5,  5,  0, -5],
        [0,  0,  5,  5,  5,  5,  0, -5],
        [-10,  5,  5,  5,  5,  5,  0,-10],
        [-10,  0,  5,  0,  0,  0,  0,-10],
        [-20,-10,-10, -5, -5,-10,-10,-20]
    ],
    'k': [
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-30,-40,-40,-50,-50,-40,-40,-30],
        [-20,-30,-30,-40,-40,-30,-30,-20],
        [-10,-20,-20,-20,-20,-20,-20,-10],
        [20, 20,  0,  0,  0,  0, 20, 20],
        [20, 30, 10,  0,  0, 10, 30, 20]
    ]
}

LEVELS = {
    1: {"name": "1: Boshlang'ich", "depth": 1, "quiesce": False, "noise": 140},
    2: {"name": "2: Oson",         "depth": 2, "quiesce": False, "noise": 45},
    3: {"name": "3: Qiyin",        "depth": 3, "quiesce": False, "noise": 10},
    4: {"name": "4: FM",           "depth": 3, "quiesce": True,  "noise": 0},
    5: {"name": "5: GM",           "depth": 4, "quiesce": True,  "noise": 0},
}

KN = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
KG = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
DG = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
ST = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def white(p):
    return p.isupper()


def on(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def eval_to_win_prob(cp_score):
    x = max(-20.0, min(20.0, cp_score / 220.0))
    return round((1.0 / (1.0 + math.exp(-x))) * 100.0, 1)


def move_to_san(board_before, m):
    r, c, rr, cc, f = m
    p = board_before[r][c]
    cap = board_before[rr][cc] != '.' or f == 'ep'
    if f == 'oo':
        return "O-O"
    if f == 'ooo':
        return "O-O-O"
    lp = p.lower()
    src = f"{FILES[c]}{8 - r}"
    dst = f"{FILES[cc]}{8 - rr}"
    if lp == 'p':
        base = f"{FILES[c]}x{dst}" if cap else dst
    else:
        piece_let = lp.upper()
        base = f"{piece_let}{src}x{dst}" if cap else f"{piece_let}{dst}"
    if f in ('q', 'r', 'b', 'n'):
        base += f"={f.upper()}"
    return base


class Game:
    def __init__(self):
        self.b = [row[:] for row in START]
        self.turn = 'w'
        self.castle = set("KQkq")
        self.ep = None
        self.hist = []

    def attacked(self, r, c, by):
        b = self.b
        pw = 'P' if by == 'w' else 'p'
        dr = 1 if by == 'w' else -1
        for dc in (-1, 1):
            rr, cc = r + dr, c + dc
            if on(rr, cc) and b[rr][cc] == pw:
                return True
        n = 'N' if by == 'w' else 'n'
        for dr_, dc_ in KN:
            rr, cc = r + dr_, c + dc_
            if on(rr, cc) and b[rr][cc] == n:
                return True
        k = 'K' if by == 'w' else 'k'
        for dr_, dc_ in KG:
            rr, cc = r + dr_, c + dc_
            if on(rr, cc) and b[rr][cc] == k:
                return True
        for dirs, pcs in ((DG, 'bq'), (ST, 'rq')):
            for dr_, dc_ in dirs:
                rr, cc = r + dr_, c + dc_
                while on(rr, cc):
                    p = b[rr][cc]
                    if p != '.':
                        if (white(p) == (by == 'w')) and p.lower() in pcs:
                            return True
                        break
                    rr += dr_
                    cc += dc_
        return False

    def find_king(self, side):
        k = 'K' if side == 'w' else 'k'
        for r in range(8):
            for c in range(8):
                if self.b[r][c] == k:
                    return r, c
        return 0, 0

    def in_check(self, side):
        r, c = self.find_king(side)
        return self.attacked(r, c, 'b' if side == 'w' else 'w')

    def pseudo(self):
        b, t = self.b, self.turn
        out = []
        me_white = (t == 'w')
        for r in range(8):
            for c in range(8):
                p = b[r][c]
                if p == '.' or white(p) != me_white:
                    continue
                lp = p.lower()
                if lp == 'p':
                    d = -1 if me_white else 1
                    start = 6 if me_white else 1
                    last = 0 if me_white else 7
                    if on(r + d, c) and b[r + d][c] == '.':
                        self._pawn(out, r, c, r + d, c, last)
                        if r == start and b[r + 2 * d][c] == '.':
                            out.append((r, c, r + 2 * d, c, None))
                    for dc in (-1, 1):
                        rr, cc = r + d, c + dc
                        if not on(rr, cc):
                            continue
                        q = b[rr][cc]
                        if q != '.' and white(q) != me_white:
                            self._pawn(out, r, c, rr, cc, last)
                        elif (rr, cc) == self.ep:
                            out.append((r, c, rr, cc, 'ep'))
                elif lp in 'nk':
                    for dr, dc in (KN if lp == 'n' else KG):
                        rr, cc = r + dr, c + dc
                        if on(rr, cc) and (b[rr][cc] == '.' or white(b[rr][cc]) != me_white):
                            out.append((r, c, rr, cc, None))
                    if lp == 'k':
                        self._castle(out, r, c, me_white)
                else:
                    dirs = DG if lp == 'b' else ST if lp == 'r' else DG + ST
                    for dr, dc in dirs:
                        rr, cc = r + dr, c + dc
                        while on(rr, cc):
                            q = b[rr][cc]
                            if q == '.':
                                out.append((r, c, rr, cc, None))
                            else:
                                if white(q) != me_white:
                                    out.append((r, c, rr, cc, None))
                                break
                            rr += dr
                            cc += dc
        return out

    def _pawn(self, out, r, c, rr, cc, last):
        if rr == last:
            for pr in 'qrbn':
                out.append((r, c, rr, cc, pr))
        else:
            out.append((r, c, rr, cc, None))

    def _castle(self, out, r, c, w):
        row = 7 if w else 0
        if r != row or c != 4:
            return
        en = 'b' if w else 'w'
        if self.attacked(row, 4, en):
            return
        K, Q = ('K', 'Q') if w else ('k', 'q')
        rook = 'R' if w else 'r'
        if K in self.castle and self.b[row][7] == rook and \
                self.b[row][5] == '.' and self.b[row][6] == '.' and \
                not self.attacked(row, 5, en) and not self.attacked(row, 6, en):
            out.append((row, 4, row, 6, 'oo'))
        if Q in self.castle and self.b[row][0] == rook and \
                self.b[row][1] == '.' and self.b[row][2] == '.' and self.b[row][3] == '.' and \
                not self.attacked(row, 3, en) and not self.attacked(row, 2, en):
            out.append((row, 4, row, 2, 'ooo'))

    def legal(self, captures_only=False):
        res = []
        side = self.turn
        for m in self.pseudo():
            if captures_only:
                is_cap = (self.b[m[2]][m[3]] != '.') or (m[4] == 'ep') or (m[4] == 'q')
                if not is_cap:
                    continue
            self.push(m)
            if not self.in_check(side):
                res.append(m)
            self.pop()
        return res

    def push(self, m):
        r, c, rr, cc, f = m
        b = self.b
        p = b[r][c]
        cap = b[rr][cc]
        undo = (m, p, cap, self.castle.copy(), self.ep)
        b[rr][cc] = p
        b[r][c] = '.'
        if f == 'ep':
            undo += (b[r][cc],)
            b[r][cc] = '.'
        elif f == 'oo':
            b[rr][5], b[rr][7] = b[rr][7], '.'
        elif f == 'ooo':
            b[rr][3], b[rr][0] = b[rr][0], '.'
        elif f in ('q', 'r', 'b', 'n'):
            b[rr][cc] = f.upper() if white(p) else f
        self.ep = None
        if p.lower() == 'p' and abs(rr - r) == 2:
            self.ep = ((r + rr) // 2, c)
        for sq, ch in (((7, 4), "KQ"), ((0, 4), "kq"), ((7, 0), "Q"), ((7, 7), "K"),
                       ((0, 0), "q"), ((0, 7), "k")):
            if (r, c) == sq or (rr, cc) == sq:
                for x in ch:
                    self.castle.discard(x)
        self.hist.append(undo)
        self.turn = 'b' if self.turn == 'w' else 'w'

    def pop(self):
        undo = self.hist.pop()
        m, p, cap, castle, ep = undo[:5]
        r, c, rr, cc, f = m
        b = self.b
        b[r][c] = p
        b[rr][cc] = cap
        if f == 'ep':
            b[r][cc] = undo[5]
        elif f == 'oo':
            b[rr][7], b[rr][5] = b[rr][5], '.'
        elif f == 'ooo':
            b[rr][0], b[rr][3] = b[rr][3], '.'
        self.castle = castle
        self.ep = ep
        self.turn = 'b' if self.turn == 'w' else 'w'

    def evaluate(self):
        s = 0
        b = self.b
        for r in range(8):
            row = b[r]
            for c in range(8):
                p = row[c]
                if p == '.':
                    continue
                lp = p.lower()
                if white(p):
                    s += VAL[lp] + PST[lp][r][c]
                else:
                    s -= VAL[lp] + PST[lp][7 - r][c]
        return s

    def order_moves(self, moves):
        b = self.b
        def score(m):
            sc = 0
            victim = b[m[2]][m[3]]
            if victim != '.':
                attacker = b[m[0]][m[1]]
                sc += 10 * VAL[victim.lower()] - VAL[attacker.lower()]
            if m[4] in ('q', 'r', 'b', 'n'):
                sc += VAL[m[4]]
            return sc
        moves.sort(key=score, reverse=True)

    def quiesce(self, alpha, beta, qdepth=0):
        stand_pat = self.evaluate()
        if self.turn == 'w':
            if stand_pat >= beta:
                return beta
            if stand_pat > alpha:
                alpha = stand_pat
            if qdepth >= 3:
                return stand_pat
            moves = self.legal(captures_only=True)
            self.order_moves(moves)
            for m in moves:
                self.push(m)
                score = self.quiesce(alpha, beta, qdepth + 1)
                self.pop()
                if score >= beta:
                    return beta
                if score > alpha:
                    alpha = score
            return alpha
        else:
            if stand_pat <= alpha:
                return alpha
            if stand_pat < beta:
                beta = stand_pat
            if qdepth >= 3:
                return stand_pat
            moves = self.legal(captures_only=True)
            self.order_moves(moves)
            for m in moves:
                self.push(m)
                score = self.quiesce(alpha, beta, qdepth + 1)
                self.pop()
                if score <= alpha:
                    return alpha
                if score < beta:
                    beta = score
            return beta

    def search(self, depth, alpha, beta, use_quiesce):
        moves = self.legal()
        if not moves:
            if self.in_check(self.turn):
                return (-99999 - depth) if self.turn == 'w' else (99999 + depth)
            return 0
        if depth == 0:
            return self.quiesce(alpha, beta) if use_quiesce else self.evaluate()

        self.order_moves(moves)

        if self.turn == 'w':
            best = -10 ** 9
            for m in moves:
                self.push(m)
                best = max(best, self.search(depth - 1, alpha, beta, use_quiesce))
                self.pop()
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
            return best
        best = 10 ** 9
        for m in moves:
            self.push(m)
            best = min(best, self.search(depth - 1, alpha, beta, use_quiesce))
            self.pop()
            beta = min(beta, best)
            if alpha >= beta:
                break
        return best

    def best_move(self, level_id=2):
        cfg = LEVELS[level_id]
        depth = cfg["depth"]
        use_q = cfg["quiesce"]
        noise = cfg["noise"]

        moves = self.legal()
        if not moves:
            return None
        random.shuffle(moves)
        self.order_moves(moves)

        side = self.turn
        best, bm = None, moves[0]
        alpha, beta = -10 ** 9, 10 ** 9

        for m in moves:
            self.push(m)
            s = self.search(depth - 1, alpha, beta, use_q)
            self.pop()
            if noise > 0:
                s += random.randint(-noise, noise)
            if best is None or (s > best if side == 'w' else s < best):
                best, bm = s, m
            if noise == 0:
                if side == 'w':
                    alpha = max(alpha, best)
                else:
                    beta = min(beta, best)
        return bm


# ================= KIVY INTERFEYS =================

class Particle:
    def __init__(self, x, y, vx, vy, color, size, life):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.color = color
        self.size = size
        self.life = life

    def step(self):
        self.x += self.vx
        self.y += self.vy
        self.vy -= 0.35
        self.life -= 1
        return self.life > 0


class ProbChartWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.win_prob_w = 50.0
        self.history = [50.0]
        self.bind(pos=self.redraw, size=self.redraw)

    def set_data(self, prob_w, history):
        self.win_prob_w = prob_w
        self.history = list(history)
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        x0, y0, w, h = self.x, self.y, self.width, self.height
        if w <= 10 or h <= 10:
            return

        with self.canvas:
            # Fon
            Color(0.10, 0.10, 0.13, 1)
            Rectangle(pos=(x0, y0), size=(w, h))

            # Yuqori shkala (Oq vs Qora)
            bar_h = max(8, h * 0.35)
            bar_y = y0 + h - bar_h
            w_px = (self.win_prob_w / 100.0) * w

            Color(0.92, 0.92, 0.95, 1)
            Rectangle(pos=(x0, bar_y), size=(w_px, bar_h))

            Color(0.24, 0.24, 0.30, 1)
            Rectangle(pos=(x0 + w_px, bar_y), size=(max(0, w - w_px), bar_h))

            # 50% markaz chizig'i
            Color(1.0, 0.62, 0.04, 1)
            Line(points=[x0 + w * 0.5, bar_y, x0 + w * 0.5, bar_y + bar_h], width=1.5)

            # Pastki mini-grafik
            g_h = max(6, bar_y - y0 - 4)
            Color(0.08, 0.08, 0.10, 1)
            Rectangle(pos=(x0, y0 + 2), size=(w, g_h))

            mid_y = y0 + 2 + g_h * 0.5
            Color(0.25, 0.25, 0.32, 1)
            Line(points=[x0, mid_y, x0 + w, mid_y], width=1)

            if len(self.history) >= 2:
                pts = []
                step_x = (w - 6) / max(1, len(self.history) - 1)
                for idx, val in enumerate(self.history):
                    px = x0 + 3 + idx * step_x
                    py = y0 + 2 + (val / 100.0) * g_h
                    pts.extend([px, py])
                Color(0.30, 0.69, 0.31, 1)
                Line(points=pts, width=2)

                Color(1.0, 0.84, 0.0, 1)
                Ellipse(pos=(pts[-2] - 4, pts[-1] - 4), size=(8, 8))


class BoardWidget(Widget):
    def __init__(self, chess_app, **kwargs):
        super().__init__(**kwargs)
        self.app = chess_app
        self.bind(pos=self.redraw, size=self.redraw)

    def get_board_metrics(self):
        pad = max(24, min(self.width, self.height) * 0.05)
        avail_w = max(80, self.width - 2 * pad)
        avail_h = max(80, self.height - 2 * pad)
        sz = min(avail_w, avail_h) / 8.0
        bw = sz * 8.0
        bx = self.x + (self.width - bw) / 2.0
        by = self.y + (self.height - bw) / 2.0
        return bx, by, sz, pad

    def draw_vector_piece(self, cx, cy, s, p):
        is_w = white(p)
        lp = p.lower()
        lw = max(1.5, s * 0.032)

        def poly(pts, rgba, line_rgba=(0.08, 0.08, 0.10, 1), w=lw):
            Color(*rgba)
            # Kivy polygon uchun oddiy uchburchaklarga bo'lib chizish yoki Line kontur
            if len(pts) == 6:
                Triangle(points=pts)
            Color(*line_rgba)
            Line(points=pts + pts[:2], width=w, close=True)

        # Vektor figura asoslari (an'anaviy shaxmat siluetlari)
        yb = cy - s * 0.36
        if lp == 'p':
            # Piyoda tanasi va boshi
            if is_w:
                Color(1, 1, 1, 1)
            else:
                Color(0.16, 0.16, 0.20, 1)
            Triangle(points=[cx - s * 0.22, yb, cx + s * 0.22, yb, cx, yb + s * 0.44])
            Ellipse(pos=(cx - s * 0.14, yb + s * 0.40), size=(s * 0.28, s * 0.28))
            Color(0.08, 0.08, 0.10, 1)
            Line(points=[cx - s * 0.24, yb, cx + s * 0.24, yb], width=lw * 1.3)
            Line(circle=(cx, yb + s * 0.54, s * 0.14), width=lw)

        elif lp == 'r':
            Color(*(1, 1, 1, 1) if is_w else (0.16, 0.16, 0.20, 1))
            Rectangle(pos=(cx - s * 0.22, yb), size=(s * 0.44, s * 0.56))
            Rectangle(pos=(cx - s * 0.26, yb + s * 0.54), size=(s * 0.52, s * 0.16))
            Color(0.08, 0.08, 0.10, 1)
            Rectangle(pos=(cx - s * 0.22, yb), size=(s * 0.44, s * 0.56), width=lw)
            Rectangle(pos=(cx - s * 0.26, yb + s * 0.54), size=(s * 0.52, s * 0.16), width=lw)

        elif lp == 'n':
            Color(*(1, 1, 1, 1) if is_w else (0.16, 0.16, 0.20, 1))
            Triangle(points=[cx - s * 0.24, yb, cx + s * 0.22, yb, cx + s * 0.12, yb + s * 0.64])
            Triangle(points=[cx - s * 0.24, yb + s * 0.24, cx + s * 0.12, yb + s * 0.64, cx - s * 0.28, yb + s * 0.42])
            Color(0.08, 0.08, 0.10, 1)
            Line(points=[cx - s * 0.24, yb, cx + s * 0.22, yb, cx + s * 0.12, yb + s * 0.64, cx - s * 0.28, yb + s * 0.42], width=lw, close=True)
            Color(*(0.1, 0.1, 0.12, 1) if is_w else (0.9, 0.9, 0.95, 1))
            Ellipse(pos=(cx - s * 0.14, yb + s * 0.44), size=(s * 0.06, s * 0.06))

        elif lp == 'b':
            Color(*(1, 1, 1, 1) if is_w else (0.16, 0.16, 0.20, 1))
            Triangle(points=[cx - s * 0.23, yb, cx + s * 0.23, yb, cx, yb + s * 0.62])
            Ellipse(pos=(cx - s * 0.06, yb + s * 0.60), size=(s * 0.12, s * 0.12))
            Color(0.08, 0.08, 0.10, 1)
            Line(points=[cx - s * 0.23, yb, cx + s * 0.23, yb, cx, yb + s * 0.62], width=lw, close=True)
            Line(points=[cx - s * 0.08, yb + s * 0.28, cx + s * 0.08, yb + s * 0.40], width=lw)

        elif lp == 'q':
            Color(*(1, 1, 1, 1) if is_w else (0.16, 0.16, 0.20, 1))
            Triangle(points=[cx - s * 0.26, yb, cx + s * 0.26, yb, cx, yb + s * 0.68])
            Triangle(points=[cx - s * 0.26, yb, cx + s * 0.10, yb, cx - s * 0.22, yb + s * 0.56])
            Triangle(points=[cx - s * 0.10, yb, cx + s * 0.26, yb, cx + s * 0.22, yb + s * 0.56])
            Color(0.08, 0.08, 0.10, 1)
            Line(points=[cx - s * 0.26, yb, cx - s * 0.28, yb + s * 0.58, cx - s * 0.12, yb + s * 0.36, cx, yb + s * 0.68, cx + s * 0.12, yb + s * 0.36, cx + s * 0.28, yb + s * 0.58, cx + s * 0.26, yb], width=lw, close=True)

        elif lp == 'k':
            Color(*(1, 1, 1, 1) if is_w else (0.16, 0.16, 0.20, 1))
            Rectangle(pos=(cx - s * 0.22, yb), size=(s * 0.44, s * 0.56))
            Triangle(points=[cx - s * 0.26, yb + s * 0.46, cx + s * 0.26, yb + s * 0.46, cx, yb + s * 0.70])
            Color(0.08, 0.08, 0.10, 1)
            Rectangle(pos=(cx - s * 0.22, yb), size=(s * 0.44, s * 0.56), width=lw)
            # Xoch belgisi
            Line(points=[cx, yb + s * 0.66, cx, yb + s * 0.84], width=lw * 1.2)
            Line(points=[cx - s * 0.08, yb + s * 0.76, cx + s * 0.08, yb + s * 0.76], width=lw * 1.2)

    def redraw(self, *args):
        self.canvas.clear()
        bx, by, sz, _ = self.get_board_metrics()
        g = self.app.g
        last = g.hist[-1][0] if g.hist else None
        chk = g.find_king(g.turn) if g.in_check(g.turn) else None

        with self.canvas:
            # Ramka
            Color(0.21, 0.21, 0.25, 1)
            Rectangle(pos=(bx - 4, by - 4), size=(sz * 8 + 8, sz * 8 + 8))

            for r in range(8):
                # Kivy da y pastdan yuqoriga, shaxmatda r=0 yuqori qator (8-qator)
                ry = by + (7 - r) * sz
                for c in range(8):
                    rx = bx + c * sz
                    is_light = (r + c) % 2 == 0

                    if is_light:
                        rgba = (0.92, 0.92, 0.82, 1)
                    else:
                        rgba = (0.45, 0.58, 0.32, 1)

                    if last and (r, c) in ((last[0], last[1]), (last[2], last[3])):
                        rgba = (0.96, 0.96, 0.51, 1) if is_light else (0.72, 0.79, 0.26, 1)
                    if self.app.sel == (r, c):
                        rgba = (0.96, 0.96, 0.51, 1)
                    if chk == (r, c):
                        rgba = (0.88, 0.31, 0.31, 1)

                    Color(*rgba)
                    Rectangle(pos=(rx, ry), size=(sz, sz))

                    p = g.b[r][c]
                    if p != '.':
                        self.draw_vector_piece(rx + sz / 2, ry + sz / 2, sz, p)

            # Yurish nuqtalari
            for (r, c) in self.app.targets:
                cx = bx + c * sz + sz / 2
                cy = by + (7 - r) * sz + sz / 2
                if g.b[r][c] == '.':
                    rad = sz * 0.14
                    Color(0.17, 0.17, 0.20, 0.65)
                    Ellipse(pos=(cx - rad, cy - rad), size=(rad * 2, rad * 2))
                else:
                    rad = sz * 0.42
                    Color(0.17, 0.17, 0.20, 0.85)
                    Line(circle=(cx, cy, rad), width=max(2.5, sz * 0.06))

            # Zarrachalar (G'alaba / Mag'lubiyat)
            for pt in self.app.particles:
                Color(*pt.color)
                Ellipse(pos=(pt.x - pt.size, pt.y - pt.size), size=(pt.size * 2, pt.size * 2))

            # Banner
            if self.app.over and self.app.outcome in ("win", "loss"):
                bw = sz * 6.4
                bh = sz * 1.8
                px = bx + (sz * 8 - bw) / 2
                py = by + (sz * 8 - bh) / 2
                if self.app.outcome == "win":
                    Color(0.10, 0.26, 0.20, 0.95)
                    Rectangle(pos=(px, py), size=(bw, bh))
                    Color(1.0, 0.84, 0.0, 1)
                    Line(rectangle=(px, py, bw, bh), width=3)
                else:
                    Color(0.29, 0.08, 0.10, 0.95)
                    Rectangle(pos=(px, py), size=(bw, bh))
                    Color(1.0, 0.23, 0.19, 1)
                    Line(rectangle=(px, py, bw, bh), width=3)

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        bx, by, sz, _ = self.get_board_metrics()
        c = int((touch.x - bx) // sz)
        r = 7 - int((touch.y - by) // sz)
        if on(r, c):
            self.app.handle_square_click(r, c)
            return True
        return super().on_touch_down(touch)


class ChessKivyApp(App):
    def build(self):
        Window.clearcolor = (0.12, 0.12, 0.14, 1)
        self.g = Game()
        self.level_id = 2
        self.sel = None
        self.targets = []
        self.busy = False
        self.over = False
        self.outcome = None
        self.promo_moves = []
        self.last_eval_text = "Yangi o'yin boshlandi"
        self.win_prob_w = 50.0
        self.prob_history = [50.0]
        self.particles = []
        self.anim_ev = None

        root = BoxLayout(orientation="vertical", padding=8, spacing=5)

        self.status_lbl = Label(
            text="Sizning yurishingiz (Oq)",
            size_hint_y=None, height=34,
            font_size="17sp", bold=True,
            color=(0.30, 0.85, 0.45, 1)
        )
        root.add_widget(self.status_lbl)

        self.eval_lbl = Label(
            text=self.last_eval_text,
            size_hint_y=None, height=26,
            font_size="14sp", bold=True,
            color=(0.75, 0.75, 0.85, 1)
        )
        root.add_widget(self.eval_lbl)

        self.prob_lbl = Label(
            text="Yutuq ehtimoli: Oq 50.0%  |  Qora 50.0%",
            size_hint_y=None, height=22,
            font_size="13sp", bold=True,
            color=(0.90, 0.90, 0.95, 1)
        )
        root.add_widget(self.prob_lbl)

        self.prob_chart = ProbChartWidget(size_hint_y=None, height=34)
        root.add_widget(self.prob_chart)

        self.black_lbl = Label(
            text="", size_hint_y=None, height=24,
            font_size="13sp", color=(0.70, 0.70, 0.76, 1)
        )
        root.add_widget(self.black_lbl)

        self.board = BoardWidget(self, size_hint_y=1)
        root.add_widget(self.board)

        self.white_lbl = Label(
            text="", size_hint_y=None, height=24,
            font_size="13sp", color=(0.88, 0.88, 0.92, 1)
        )
        root.add_widget(self.white_lbl)

        btn_bar = BoxLayout(size_hint_y=None, height=44, spacing=6)
        btn_undo = Button(text="Orqaga", font_size="14sp", bold=True,
                          background_color=(0.24, 0.24, 0.30, 1))
        btn_undo.bind(on_release=lambda *_: self.undo_move())

        btn_new = Button(text="Yangi", font_size="14sp", bold=True,
                         background_color=(0.24, 0.24, 0.30, 1))
        btn_new.bind(on_release=lambda *_: self.new_game())

        self.btn_lvl = Button(text=f"{LEVELS[self.level_id]['name']}",
                              font_size="14sp", bold=True,
                              background_color=(0.29, 0.42, 0.21, 1))
        self.btn_lvl.bind(on_release=lambda *_: self.open_level_popup())

        btn_bar.add_widget(btn_undo)
        btn_bar.add_widget(btn_new)
        btn_bar.add_widget(self.btn_lvl)
        root.add_widget(btn_bar)

        self.refresh_ui()
        return root

    def classify_move(self, side_moved, board_before, m, eval_before, eval_after):
        san = move_to_san(board_before, m)
        sign = 1 if side_moved == 'w' else -1
        delta = (eval_after - eval_before) * sign
        p_moved = board_before[m[0]][m[1]].lower()
        target_p = board_before[m[2]][m[3]].lower()
        is_capture = (target_p != '.') or (m[4] == 'ep')
        moved_valuable = p_moved in ('q', 'r', 'b', 'n')
        under_attack = self.g.attacked(m[2], m[3], 'b' if side_moved == 'w' else 'w')

        if delta >= 180 and (is_capture or under_attack):
            return f"Yurish: {san} ({eval_after / 100:+.1f})  BRILLIANT (!!)"
        if moved_valuable and under_attack and not is_capture and delta >= 60:
            return f"Yurish: {san} ({eval_after / 100:+.1f})  BRILLIANT (!!)"
        if delta <= -280:
            return f"Yurish: {san} ({eval_after / 100:+.1f})  MISS / QO'POL XATO (??)"
        if delta <= -110:
            return f"Yurish: {san} ({eval_after / 100:+.1f})  XATO (?)"
        if delta >= 90:
            return f"Yurish: {san} ({eval_after / 100:+.1f})  Kuchli yurish (!)"
        return f"Yurish: {san} ({eval_after / 100:+.1f})  Normal"

    def trigger_outcome_effect(self, outcome):
        self.outcome = outcome
        bx, by, sz, _ = self.board.get_board_metrics()
        self.particles = []
        if outcome == "win":
            cols = [(1, 0.84, 0, 1), (0.3, 0.8, 0.4, 1), (0, 0.9, 1, 1), (1, 1, 1, 1)]
            for _ in range(60):
                px = random.uniform(bx, bx + sz * 8)
                py = random.uniform(by + sz * 4, by + sz * 8)
                self.particles.append(Particle(
                    px, py, random.uniform(-3, 3), random.uniform(1, 5),
                    random.choice(cols), random.randint(4, 8), random.randint(25, 50)
                ))
        elif outcome == "loss":
            cols = [(1, 0.23, 0.19, 1), (0.6, 0.1, 0.1, 1), (1, 0.45, 0.45, 1)]
            for _ in range(40):
                px = random.uniform(bx, bx + sz * 8)
                py = random.uniform(by, by + sz * 8)
                self.particles.append(Particle(
                    px, py, random.uniform(-1.5, 1.5), random.uniform(-3, -0.5),
                    random.choice(cols), random.randint(4, 7), random.randint(25, 45)
                ))
        if not self.anim_ev:
            self.anim_ev = Clock.schedule_interval(self.step_particles, 1 / 30.0)

    def step_particles(self, dt):
        if self.particles:
            self.particles = [p for p in self.particles if p.step()]
            self.board.redraw()
            return True
        self.anim_ev = None
        self.board.redraw()
        return False

    def open_level_popup(self):
        if self.busy:
            return
        mv = ModalView(size_hint=(0.8, 0.55), background_color=(0, 0, 0, 0.6))
        box = BoxLayout(orientation="vertical", padding=12, spacing=6)
        with box.canvas.before:
            Color(0.16, 0.16, 0.20, 1)
            Rectangle(pos=box.pos, size=box.size)
        box.bind(pos=lambda w, *_: setattr(w.canvas.before.children[1], "pos", w.pos),
                 size=lambda w, *_: setattr(w.canvas.before.children[1], "size", w.size))

        box.add_widget(Label(text="Qiyinlik darajasi", font_size="18sp", bold=True, size_hint_y=None, height=36))
        for lid, info in LEVELS.items():
            b = Button(text=f"{'>> ' if lid == self.level_id else ''}{info['name']}", font_size="15sp", bold=True)
            b.bind(on_release=lambda _, i=lid, mview=mv: self.select_level(i, mview))
            box.add_widget(b)
        mv.add_widget(box)
        mv.open()

    def select_level(self, lid, mv):
        self.level_id = lid
        self.btn_lvl.text = LEVELS[lid]["name"]
        mv.dismiss()
        self.refresh_ui()

    def show_promotion_popup(self, moves):
        self.promo_moves = moves
        mv = ModalView(size_hint=(0.85, 0.35), background_color=(0, 0, 0, 0.6))
        box = BoxLayout(orientation="vertical", padding=10, spacing=8)
        box.add_widget(Label(text="Piyodani aylantirish", font_size="17sp", bold=True, size_hint_y=None, height=30))
        row = BoxLayout(spacing=6)
        for code, title in [('q', 'Farzin'), ('r', 'Rux'), ('b', 'Fil'), ('n', 'Ot')]:
            btn = Button(text=title, font_size="14sp", bold=True)
            btn.bind(on_release=lambda _, c=code, mview=mv: self.finish_promo(c, mview))
            row.add_widget(btn)
        box.add_widget(row)
        mv.add_widget(box)
        mv.open()

    def finish_promo(self, choice, mv):
        mv.dismiss()
        m = [x for x in self.promo_moves if x[4] == choice][0]
        self.execute_move(m)

    def handle_square_click(self, r, c):
        if self.busy or self.over or self.g.turn != 'w':
            return
        g = self.g
        if self.sel and (r, c) in self.targets:
            matching = [m for m in g.legal() if m[:4] == (self.sel[0], self.sel[1], r, c)]
            if len(matching) > 1:
                self.show_promotion_popup(matching)
            else:
                self.execute_move(matching[0])
            return
        p = g.b[r][c]
        if p != '.' and white(p):
            self.sel = (r, c)
            self.targets = [(m[2], m[3]) for m in g.legal() if (m[0], m[1]) == (r, c)]
        else:
            self.sel, self.targets = None, []
        self.board.redraw()

    def execute_move(self, m):
        side_moved = self.g.turn
        board_before = [row[:] for row in self.g.b]
        eval_before = self.g.evaluate()
        self.g.push(m)
        eval_after = self.g.evaluate()
        self.last_eval_text = self.classify_move(side_moved, board_before, m, eval_before, eval_after)
        self.win_prob_w = eval_to_win_prob(eval_after)
        self.prob_history.append(self.win_prob_w)
        self.sel, self.targets = None, []
        if self.g.legal():
            self.busy = True
            self.refresh_ui()
            Clock.schedule_once(self.ai_move, 0.08)
        else:
            self.refresh_ui()

    def ai_move(self, dt):
        if self.g.legal():
            bm = self.g.best_move(self.level_id)
            if bm:
                side_moved = self.g.turn
                board_before = [row[:] for row in self.g.b]
                eval_before = self.g.evaluate()
                self.g.push(bm)
                eval_after = self.g.evaluate()
                self.last_eval_text = self.classify_move(side_moved, board_before, bm, eval_before, eval_after)
                self.win_prob_w = eval_to_win_prob(eval_after)
                self.prob_history.append(self.win_prob_w)
        self.busy = False
        self.refresh_ui()

    def refresh_ui(self):
        g = self.g
        init_c = {'p': 8, 'n': 2, 'b': 2, 'r': 2, 'q': 1}
        cw = {'p': 0, 'n': 0, 'b': 0, 'r': 0, 'q': 0}
        cb = {'p': 0, 'n': 0, 'b': 0, 'r': 0, 'q': 0}
        for r in range(8):
            for c in range(8):
                p = g.b[r][c]
                if p != '.' and p.lower() != 'k':
                    (cw if white(p) else cb)[p.lower()] += 1
        cap_w, cap_b, sw, sb = [], [], 0, 0
        for k in ('q', 'r', 'b', 'n', 'p'):
            cap_w.extend([GLYPH[k]] * max(0, init_c[k] - cb[k]))
            cap_b.extend([GLYPH[k]] * max(0, init_c[k] - cw[k]))
            sw += cw[k] * MAT_VAL[k]
            sb += cb[k] * MAT_VAL[k]
        diff = sw - sb
        lvl_short = LEVELS[self.level_id]["name"].split(": ")[1]
        self.black_lbl.text = f"Kompyuter ({lvl_short})  {' '.join(cap_b)}{f'  +{-diff}' if diff < 0 else ''}"
        self.white_lbl.text = f"Siz  {' '.join(cap_w)}{f'  +{diff}' if diff > 0 else ''}"
        self.eval_lbl.text = self.last_eval_text

        if not g.legal():
            was_over = self.over
            self.over = True
            if g.in_check(g.turn):
                if g.turn == 'w':
                    self.win_prob_w = 0.0
                    self.status_lbl.text = f"MAT! Qora ({lvl_short}) yutdi"
                    if not was_over:
                        self.trigger_outcome_effect("loss")
                else:
                    self.win_prob_w = 100.0
                    self.status_lbl.text = "MAT! Siz g'alaba qozondingiz!"
                    if not was_over:
                        self.trigger_outcome_effect("win")
            else:
                self.win_prob_w = 50.0
                self.status_lbl.text = "PAT! Durang"
                self.outcome = "draw"
            if self.prob_history:
                self.prob_history[-1] = self.win_prob_w
        elif self.busy:
            self.status_lbl.text = f"Kompyuter ({lvl_short}) o'ylayapti..."
        elif g.in_check(g.turn):
            self.status_lbl.text = "SHOH! Shohni himoya qiling"
        else:
            self.status_lbl.text = "Sizning yurishingiz (Oq)"

        self.prob_lbl.text = f"Yutuq ehtimoli: Oq {self.win_prob_w:.1f}%  |  Qora {100.0 - self.win_prob_w:.1f}%"
        self.prob_chart.set_data(self.win_prob_w, self.prob_history)
        self.board.redraw()

    def undo_move(self):
        if self.busy:
            return
        if len(self.g.hist) >= 2:
            self.g.pop()
            self.g.pop()
            if len(self.prob_history) > 2:
                self.prob_history.pop()
                self.prob_history.pop()
            self.win_prob_w = self.prob_history[-1]
        self.sel, self.targets, self.over, self.outcome = None, [], False, None
        self.particles = []
        self.last_eval_text = "Yurish bekor qilindi"
        self.refresh_ui()

    def new_game(self):
        if self.busy:
            return
        self.g = Game()
        self.sel, self.targets, self.over, self.outcome = None, [], False, None
        self.particles = []
        self.win_prob_w = 50.0
        self.prob_history = [50.0]
        self.last_eval_text = "Yangi o'yin boshlandi"
        self.refresh_ui()


if __name__ == "__main__":
    ChessKivyApp().run()
