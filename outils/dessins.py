"""Dessine les schémas des notions dans data/dessins/. Cadre de 400 x 230, texte de 15 au moins, couleurs du site.
Ajouter un dessin : écrire une fonction portant le nom du fichier (les tirets deviennent des _), puis relancer ce script."""
import json, math, random
from html import escape
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ENCRE, BLEU, NUIT, CLAIR, CIEL, MOYEN, JAUNE, GRIS = ["var(--%s)" % v for v in ("ink", "accent", "r5", "r1", "r2", "r3", "hi", "grey")]

def T(x, y, t, s=17, g=500, c=ENCRE, a="middle"): return f'<text x="{x}" y="{y}" font-size="{s}" font-weight="{g}" fill="{c}" text-anchor="{a}">{escape(t)}</text>'
def R(x, y, l, h, f="#fff", r=8, b=ENCRE, e=2, p=""): return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="{r}" fill="{f}" stroke="{b}" stroke-width="{e}" {p}/>'
def C(x, y, r, f="#fff", b=ENCRE, e=2): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{b}" stroke-width="{e}"/>'
def P(d, b=ENCRE, e=2.5, f="none", p=""): return f'<path d="{d}" fill="{f}" stroke="{b}" stroke-width="{e}" stroke-linecap="round" stroke-linejoin="round" {p}/>'
def F(x1, y1, x2, y2, b=ENCRE, e=2.5):
    a = math.atan2(y2 - y1, x2 - x1); q = [(x2 - 9 * math.cos(a + k), y2 - 9 * math.sin(a + k)) for k in (.5, -.5)]
    return P(f"M{x1} {y1}L{x2} {y2}M{q[0][0]:.1f} {q[0][1]:.1f}L{x2} {y2}L{q[1][0]:.1f} {q[1][1]:.1f}", b, e)
def B(x, y, l, h, t, f="#fff", c=ENCRE, s=17, g=700):  # boîte avec texte centré, | = retour
    L = t.split("|"); return R(x, y, l, h, f) + "".join(T(x + l / 2, y + h / 2 + s * .35 + (i - (len(L) - 1) / 2) * s * 1.2, m, s, g, c) for i, m in enumerate(L))
def coche(x, y, c=BLEU): return P(f"M{x-8} {y}l6 7 11-14", c, 4)
def croix(x, y, c=NUIT, r=7): return P(f"M{x-r} {y-r}l{2*r} {2*r}M{x+r} {y-r}l{-2*r} {2*r}", c, 4)
def G(x, y, k, s): return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'
def tete(x, y, k=1, f="#fff", h=CIEL): return G(x, y, k, P("M-26 34c0-20 12-28 26-28s26 8 26 28z", f=h) + C(0, -10, 15, f) + C(-5, -12, 1.5, ENCRE) + C(5, -12, 1.5, ENCRE) + P("M-5-4q5 4 10 0", e=2))
def chat(x, y, k=1, f=JAUNE, o=ENCRE, t=ENCRE): return G(x, y, k, P("M-20-4L-19-25-7-15H7L19-25 20-4C22 12 12 20 0 20S-22 12-20-4z", t, 2.5, f) + C(-8, -2, 2, o, o) + C(8, -2, 2, o, o) + P("M-4 7q4 4 8 0M-13 6h-14M13 6h14", o, 2))
def page(x, y, l=44, h=56, n=4, f="#fff", m=None): return R(x, y, l, h, f, 4) + "".join(P(f"M{x+8} {y+12+i*10}h{l-16-(i%2)*8}", JAUNE if i == m else MOYEN, 5 if i == m else 3) for i in range(n))
def barres(x, y, L, l=110, h=20, e=30, w=60): return "".join(T(x + w - 8, y + i * e + 15, t, 16, 600, a="end") + R(x + w, y + i * e, v * l, h, JAUNE if k else CIEL, 3, e=1.5) for i, (t, v, k) in enumerate(L))

def donnees(): return "".join(chat(38 + (i % 3) * 52 + (26 if i > 2 else 0), 70 + (i // 3) * 62 + (0 if i < 3 else 0), .85) for i in range(5)) + F(178, 98, 206, 98) + B(212, 68, 82, 60, "Model", NUIT, "#fff") + F(300, 98, 326, 98) + chat(358, 98, 1, NUIT, "#fff") + T(358, 62, "?", 26, 800) + T(90, 178, "Training photos", 16) + T(350, 178, "New photo", 16)
def neurones():
    col = [(55, 3), (150, 4), (245, 4), (340, 2)]; pts = [[(x, 100 + (i - (n - 1) / 2) * 46) for i in range(n)] for x, n in col]; random.seed(3)
    return "".join(P(f"M{a[0]} {a[1]}L{b[0]} {b[1]}", random.choice([CIEL, CIEL, MOYEN]), random.choice([1.2, 1.5, 3.2])) for u, v in zip(pts, pts[1:]) for a in u for b in v) + "".join(C(x, y, 14, [CLAIR, MOYEN, MOYEN, JAUNE][k]) for k, u in enumerate(pts) for x, y in u) + T(55, 216, "Input", 16) + T(197, 216, "Hidden layers", 16) + T(340, 216, "Answer", 16)
def surapprentissage():
    pt = [(14, 112), (38, 84), (60, 92), (84, 55), (108, 66), (132, 34), (152, 44)]
    cadre = lambda x, t, d, e: G(x, 22, 1, R(0, 0, 168, 142, r=6, b=CIEL) + P(d, e, 3.5) + "".join(C(a, b, 5.5, JAUNE) for a, b in pt)) + T(x + 84, 194, t, 17, 700)
    w = "M14 112C24 112 28 84 38 84S50 92 60 92 74 55 84 55 98 66 108 66 122 34 132 34 144 44 152 44"
    return cadre(18, "Good fit", "M10 108Q80 74 158 32", BLEU) + cadre(214, "Overfitting", w.replace("C24 112 28 84", "C26 150 28 50").replace("S50 92", "S48 124").replace("74 55", "74 20").replace("98 66", "98 100").replace("122 34", "120 2"), NUIT)
def carte():
    D = json.loads((DATA / "domaines.json").read_text(encoding="utf-8")); p = {d["id"]: (d["position"]["x"] * 4.1 - 5, d["position"]["y"] * 2.3 - 4) for d in D}; n = {"langage": "Language", "vision": "Vision", "agents": "Agents", "robotique": "Robotics"}
    return "".join(P(f"M{p[d['id']][0]} {p[d['id']][1]}L{p[l][0]} {p[l][1]}", CIEL, 2) for d in D for l in d["liens"]) + "".join(C(*p[i], 11 if i in n else 8, JAUNE if i in n else MOYEN) for i in p) + "".join(T(p[i][0], p[i][1] + 29, t, 16, 700) for i, t in n.items())
def diffusion():
    random.seed(7); s = ""
    for k, (b, o) in enumerate([(150, 0), (90, .35), (35, .7), (0, 1)]):
        x = 12 + k * 97; s += R(x, 50, 84, 84, "#fff", 6) + f'<g opacity="{o}">' + C(x + 58, 76, 11, JAUNE, JAUNE) + P(f"M{x+2} 132l26-42 18 24 12-14 24 32z", MOYEN, 1, MOYEN) + "</g>"
        s += "".join(f'<rect x="{x+3+random.random()*75:.0f}" y="{53+random.random()*75:.0f}" width="4" height="4" fill="{random.choice([NUIT, CIEL, MOYEN, JAUNE])}"/>' for _ in range(b)) + R(x, 50, 84, 84, "none", 6) + (F(x + 86, 92, x + 95, 92, e=2) if k < 3 else "")
    return s + T(54, 164, "Noise", 17, 700) + T(345, 164, "Picture", 17, 700)
def rlhf(): return R(16, 24, 128, 68) + T(34, 48, "A", 17, 800) + P("M34 62h90M34 76h60", CIEL, 4) + R(16, 112, 128, 68, JAUNE) + T(34, 136, "B", 17, 800) + P("M34 150h90M34 164h76", NUIT, 4) + tete(206, 92, 1.1) + P("M150 146Q190 150 200 136", e=2.5) + coche(166, 128) + F(246, 98, 276, 98) + B(284, 66, 98, 64, "Model|adjusted", NUIT, "#fff") + P("M333 138v64H80v-14", BLEU, 2.5, p='stroke-dasharray="6 6"') + T(206, 222, "New answers", 15)
def hallucinations(): return R(90, 18, 292, 50, CLAIR, 16) + T(236, 49, "What is the capital of Australia?", 16, 600) + R(18, 84, 210, 50, NUIT, 16) + T(123, 115, "It is Sydney.", 18, 700, "#fff") + croix(254, 109, BLEU, 9) + T(276, 115, "False", 17, 700, a="start") + R(18, 156, 364, 50, JAUNE, 10) + T(200, 187, "The right answer is Canberra.", 17, 700)
def temperature():
    g = lambda x, t, v: T(x + 82, 28, t, 17, 700) + "".join(R(x + i * 56, 160 - h, 44, h, JAUNE if i == 0 else CIEL, 4) + T(x + 22 + i * 56, 182, m, 16) for i, (m, h) in enumerate(zip(("blue", "grey", "green"), v)))
    return g(18, "Low", (112, 16, 5)) + g(218, "High", (58, 46, 34)) + P("M200 30v140", CIEL, 2) + T(200, 216, "The sky is…", 17, 600)
def tokens(): return T(200, 48, "unbelievable", 32, 800) + "".join(F(a, 62, b, 92, MOYEN) for a, b in ((120, 76), (205, 200), (276, 324))) + "".join(R(x, 98, l, 50, JAUNE if i == 1 else CLAIR) + T(x + l / 2, 131, t, 24, 700) + T(x + l / 2, 182, n, 19, 600, BLEU) for i, (x, l, t, n) in enumerate(((36, 80, "un", "348"), (140, 120, "believ", "9120"), (284, 80, "able", "481")))) + T(200, 216, "Made-up numbers", 15, c=GRIS)
def embeddings(): return P("M30 14v186h352", CIEL) + f'<ellipse cx="118" cy="72" rx="74" ry="48" fill="{CLAIR}"/><ellipse cx="296" cy="142" rx="74" ry="46" fill="{CLAIR}"/>' + "".join(C(x, y, 7, c) + T(x + 13, y + 6, t, 18, 700, a="start") for x, y, t, c in ((82, 60, "cat", JAUNE), (108, 92, "dog", JAUNE), (262, 130, "bus", MOYEN), (284, 162, "train", MOYEN)))
def mot_suivant(): return T(26, 50, "The cat sat on the", 23, 700, a="start") + R(238, 26, 84, 34, CLAIR, 6, p='stroke-dasharray="5 5"') + F(280, 68, 280, 92) + barres(150, 102, [("mat", 1, 1), ("sofa", .62, 0), ("moon", .07, 0)], 150, 24, 36, 64)
def contexte(): return G(-16, 0, 1, "".join(R(40 + (i % 2) * 90, 12 + i * 29, 200, 20, CLAIR if i < 3 else [CIEL, MOYEN][i % 2], 10, CIEL if i < 3 else ENCRE, 1.5) for i in range(7)) + R(30, 94, 312, 124, "none", 10, JAUNE, 5)) + T(364, 46, "Out of", 16, 600, GRIS) + T(364, 66, "view", 16, 600, GRIS) + T(364, 152, "In the", 16, 700) + T(364, 172, "window", 16, 700)
def rag(): return B(12, 22, 104, 50, "Question", JAUNE) + F(64, 76, 64, 106) + B(12, 110, 104, 50, "Search", CLAIR) + F(120, 135, 146, 135) + "".join(page(152 + i * 20, 92 + i * 12, 54, 68, 5, m=2 if i == 2 else None) for i in range(3)) + F(120, 46, 282, 46) + F(252, 145, 282, 110) + B(286, 26, 100, 86, "Model", NUIT, "#fff") + F(336, 116, 336, 152) + B(286, 156, 100, 46, "Answer", JAUNE) + T(200, 212, "Your documents", 15)
def images():
    m = ["X......X", "XX....XX", "XXXXXXXX", "XOXXXXOX", "XXXXXXXX", "XXXOOXXX", ".XXXXXX.", "..XXXX.."]
    return "".join(f'<rect x="{20+x*19}" y="{30+y*19}" width="19" height="19" fill="{ {"X": JAUNE, "O": ENCRE, ".": "#fff"}[c]}" stroke="{CIEL}"/>' for y, l in enumerate(m) for x, c in enumerate(l)) + F(184, 106, 212, 106) + barres(212, 56, [("cat", 1, 1), ("dog", .3, 0), ("fox", .18, 0)], 110, 24, 38, 54)
def voix():
    random.seed(5); return "".join(P(f"M{24+i*9} {100-h}V{100+h}", BLEU, 5) for i, h in enumerate([5, 14, 30, 44, 26, 12, 34, 52, 30, 8, 4, 18, 40, 50, 32, 46, 24, 10, 5])) + F(206, 100, 236, 100) + R(244, 66, 142, 68, JAUNE, 14) + T(315, 107, "Good morning", 19, 700) + T(105, 190, "Sound", 17) + T(315, 190, "Text", 17)
def visages(): return tete(40, 92, .95, h=JAUNE) + T(82, 100, "=", 28, 800) + tete(124, 92, .95) + T(82, 190, "Is it you?", 17, 700) + P("M176 20v180", CIEL, 2) + tete(218, 92, .95, h=JAUNE) + F(250, 92, 272, 92) + "".join(tete(302 + (i % 3) * 38, 62 + (i // 3) * 64, .62) for i in range(6)) + T(290, 190, "Who is it?", 17, 700)
def regression():
    a = [(30, 138), (52, 118), (72, 122), (98, 92), (120, 84), (142, 54), (160, 58)]; random.seed(2)
    return P("M18 20v136h160M222 20v136h160", CIEL) + P("M24 142L172 44", BLEU, 4) + "".join(C(x, y, 5.5, JAUNE) for x, y in a) + P("M240 30L362 150", NUIT, 3, p='stroke-dasharray="7 6"') + "".join(C(x, y, 6, JAUNE) for x, y in ((310, 40), (340, 52), (326, 78), (360, 84), (350, 110), (290, 48))) + "".join(R(x, y, 11, 11, MOYEN, 1) for x, y in ((236, 76), (252, 104), (240, 130), (280, 118), (300, 136), (264, 84))) + T(98, 186, "A number", 17, 700) + T(302, 186, "A category", 17, 700)
def credit(): return R(14, 30, 112, 128) + "".join((coche(36, 54 + i * 28) if v else croix(36, 54 + i * 28, r=6)) + P(f"M56 {54+i*28}h{50-i%2*12}", CIEL, 5) for i, v in enumerate((1, 1, 0, 1))) + F(132, 96, 154, 96) + P("M168 122A44 44 0 0 1 190 84", NUIT, 12) + P("M196 81A44 44 0 0 1 229 82", CIEL, 12) + P("M235 86A44 44 0 0 1 256 122", JAUNE, 12) + P("M212 122L238 96", ENCRE, 4) + C(212, 122, 6, ENCRE) + F(268, 96, 290, 96) + B(296, 66, 92, 60, "Lender", NUIT, "#fff") + T(70, 190, "Past payments", 16) + T(212, 190, "Score", 16)
def derive():
    g = lambda m: "M" + "L".join(f"{x} {160-112*math.exp(-((x-m)/42)**2):.1f}" for x in range(20, 385, 6))
    return P(g(130) + "L380 160L20 160z", MOYEN, 3, CIEL, 'fill-opacity=".55"') + P(g(252) + "L380 160L20 160z", ENCRE, 3, JAUNE, 'fill-opacity=".6"') + F(142, 30, 238, 30, NUIT) + T(122, 190, "Training data", 17, 700) + T(268, 190, "Today", 17, 700)
def boucle(): return B(10, 84, 74, 52, "Goal", JAUNE) + F(88, 110, 116, 92) + B(120, 60, 104, 48, "Decide", NUIT, "#fff") + B(272, 60, 116, 48, "Use a tool") + B(178, 156, 138, 48, "See the result", CLAIR) + F(228, 84, 268, 84) + P("M334 112v68h-14M328 173l-8 7 8 7") + P("M174 180h-2V112M165 120l7-8 7 8") + F(172, 56, 172, 28) + T(184, 34, "Done, or limit reached", 16, 600, a="start")
def outils(): return B(12, 82, 108, 60, "Assistant", NUIT, "#fff") + P("M120 112h48") + R(168, 78, 66, 68, JAUNE, 10) + T(201, 119, "MCP", 20, 800) + "".join(P(f"M234 112C256 112 250 {y} 272 {y}") + B(272, y - 24, 116, 48, t) for y, t in ((42, "Calendar"), (112, "Files"), (182, "Database")))
def memoire(): return B(12, 30, 96, 52, "Agent", NUIT, "#fff") + T(60, 108, "First steps", 16) + R(142, 48, 116, 140, JAUNE, 8) + "".join(C(142, 68 + i * 25, 4, "#fff") for i in range(5)) + "".join(P(f"M162 {76+i*24}h{76-i%2*18}", ENCRE, 3) for i in range(4)) + T(200, 214, "Notes", 17, 700) + B(292, 130, 96, 52, "Agent", NUIT, "#fff") + T(340, 208, "Later", 16) + P("M112 56h60v0", BLEU, 3) + F(160, 56, 178, 64, BLEU, 3) + F(262, 134, 288, 150, BLEU, 3)
def equipe(): return B(12, 84, 84, 52, "Lead", NUIT, "#fff") + "".join(P(f"M96 110C122 110 116 {y} 142 {y}M244 {y}C272 {y} 266 110 292 110") + B(142, y - 22, 102, 44, "Helper", CLAIR) for y in (40, 110, 180)) + B(292, 84, 96, 52, "Answer", JAUNE)
def capteurs(): return P("M10 184h380", CIEL) + R(28, 128, 76, 28, CIEL, 6) + "".join(C(x, 166, 15, NUIT) for x in (42, 88)) + P("M66 128V92", e=4) + R(44, 70, 48, 24, "#fff", 5) + C(58, 82, 6, JAUNE) + C(78, 82, 6, JAUNE) + P("M84 80L238 138M84 86L234 158", JAUNE, 3, p='stroke-dasharray="7 6"') + P("M232 184l8-44 28-16 34 18 10 42z", ENCRE, 2.5, MOYEN) + P("M112 200C190 236 300 226 358 196", BLEU, 3.5) + F(340, 207, 362, 194, BLEU, 3.5) + T(272, 108, "Rock", 17, 700)
def essais(): return R(20, 16, 232, 196, "#fff", 6) + P("M78 16v98M136 212v-98M194 16v98M136 114h-20M194 114h20", NUIT, 7) + P("M48 44V160H107V64H165V160H224", BLEU, 4, p='stroke-dasharray="2 9"') + C(48, 44, 12, MOYEN) + P("M224 138l6.500 14 15.500 2-11 11 2.700 15.500-13.700-7.400-13.700 7.400 2.700-15.500-11-11 15.500-2z", ENCRE, 2, JAUNE) + croix(224, 56) + croix(165, 190) + T(324, 74, "Dead end", 17, 700) + T(324, 96, "no reward", 16) + T(324, 148, "Star", 17, 700) + T(324, 170, "reward", 16)
def simulation():
    r = lambda x, y, k, a, b, c: G(x, y, k, R(0, 0, 84, 78, a, 4) + P("M2 54h80v22h-80z", b, 1, b) + R(50, 38, 20, 24, c, 2) + R(18, 30, 18, 14, "#fff", 3) + P("M27 44v14M18 60h18", e=4) + R(0, 0, 84, 78, "none", 4))
    return r(12, 20, .95, CLAIR, MOYEN, JAUNE) + r(102, 20, .95, NUIT, CIEL, "#fff") + r(57, 106, .95, JAUNE, NUIT, MOYEN) + F(196, 100, 230, 100) + r(240, 36, 1.68, "#fff", CLAIR, CIEL) + T(96, 212, "Simulated", 17, 700) + T(312, 212, "Real", 17, 700)
def sante(): return R(14, 18, 158, 166, NUIT, 8) + P("M84 36v44C84 96 40 76 34 130c-3 32 8 36 24 32s20-8 20-30V90M102 36M102 80", CIEL, 3) + P("M76 70C50 64 32 104 34 142c2 22 40 14 42-6zM110 70c26-6 44 34 42 72-2 22-40 14-42-6z", CIEL, 3, MOYEN, 'fill-opacity=".45"') + P("M93 34v40", CIEL, 7) + C(130, 118, 8, "#fff", "#fff") + C(130, 118, 18, "none", JAUNE, 4) + F(182, 100, 222, 100) + tete(300, 96, 1.7, h="#fff") + P("M288 128q12 18 24 0", BLEU, 3) + T(93, 212, "Scan", 17, 700) + T(300, 212, "The doctor decides", 17, 700)
def agriculture(): return P("M200 200C70 176 84 50 210 22 316 70 318 176 200 200z", NUIT, 3, CIEL) + P("M206 30L196 224M204 82l42-26M202 120l58-28M200 156l52-22M203 92l-44-16M201 130l-58-18M199 164l-46-14", NUIT, 2.5) + "".join(C(x, y, r, JAUNE, ENCRE, 2) for x, y, r in ((150, 100, 9), (168, 140, 7), (240, 112, 11), (228, 154, 7))) + R(122, 40, 152, 142, "none", 14, ENCRE, 7) + R(262, 176, 124, 42, JAUNE) + T(324, 203, "Disease likely", 17, 700)
def proteines():
    L = [NUIT, JAUNE, MOYEN, CIEL]; q = [(290, 62), (322, 54), (346, 76), (336, 106), (304, 112), (276, 98), (266, 126), (284, 152), (314, 146), (344, 138)]
    return P("M" + "L".join(f"{22+i*16.7:.0f} {106+h}" for i, h in enumerate([0, -14, -1, 14, 12, 0, -14, -14, -11, 0])), CIEL, 6) + "".join(C(22 + i * 16.7, 106 + [0, -14, -1, 14, 12, 0, -14, -14, -11, 0][i], 9, L[i % 4]) for i in range(10)) + F(194, 106, 234, 106) + P("M" + "L".join(f"{x} {y}" for x, y in q), CIEL, 6) + "".join(C(x, y, 13, L[i % 4]) for i, (x, y) in enumerate(q)) + T(98, 200, "Chain", 17, 700) + T(308, 200, "Shape", 17, 700)
def prompt(): return R(12, 22, 144, 84, CLAIR, 12) + T(84, 58, "Write about", 17, 600) + T(84, 80, "our event", 17, 600) + T(84, 136, "Vague", 17, 700) + R(176, 22, 212, 148, JAUNE, 12) + "".join(T(194, 52 + i * 25, t, 16.5, 600, a="start") for i, t in enumerate(("Invite students to", "our data science", "evening on May 12.", "80 words, friendly,", "no technical terms."))) + T(282, 198, "Clear", 17, 700)
def fine_tuning(): return B(10, 68, 100, 70, "General|model", MOYEN) + T(130, 112, "+", 30, 800) + "".join(page(150 + i * 12, 62 + i * 9, 56, 70, 5) for i in range(3)) + F(240, 104, 268, 104) + B(276, 68, 112, 70, "Specialized|model", JAUNE) + T(192, 192, "Examples of one task", 16)
def surveillance(): return R(16, 74, 368, 76, CLAIR, 0, CLAIR) + P("M16 74h368M16 150h368", MOYEN, 1.5, p='stroke-dasharray="6 6"') + P("M20 116L50 104 80 122 110 98 140 112 170 104 200 128 230 110 260 118 290 94 314 62 338 40", BLEU, 4) + C(338, 40, 11, JAUNE) + T(322, 34, "Alert", 18, 800, a="end") + T(24, 178, "Normal range", 16, 600, a="start")
def gpu(): return R(20, 24, 150, 150, CLAIR, 10) + "".join(R(34 + (i % 2) * 64, 38 + (i // 2) * 64, 56, 56, JAUNE, 4) for i in range(4)) + R(230, 24, 150, 150, CLAIR, 10) + "".join(R(241 + (i % 9) * 14.6, 35 + (i // 9) * 14.6, 11, 11, MOYEN, 1, NUIT, 1) for i in range(81)) + T(95, 206, "Processor", 17, 700) + T(305, 206, "Graphics chip", 17, 700)
def cout(): return "".join(T(18, y, a, 17, 600, a="start") + T(384, y, b, 19, 700, a="end") + P(f"M18 {y+16}h366", CIEL, 2) for y, a, b in ((44, "1,000 tokens read", "0.4 cents"), (96, "500 tokens written", "1 cent"))) + R(12, 130, 376, 62, JAUNE, 10) + T(28, 168, "Total", 20, 800, a="start") + T(372, 168, "1.4 cents", 23, 800, a="end")
def energie(): return "".join(R(14 + (i % 20) * 18.7, 12 + (i // 20) * 16.6, 14, 12.5, JAUNE if i in (0, 1, 2) else CIEL, 2, ENCRE if i < 3 else CIEL, 1.5) for i in range(200)) + R(14, 190, 15, 15, JAUNE, 2) + T(38, 204, "Data centers, 1.5% of electricity", 17, 700, a="start")
def mesurer(): return "".join(R(18 + i * 37, 66, 29, 40, CIEL if i < 7 else JAUNE, 5) for i in range(10)) + P("M18 120v10h251v-10M277 120v10h103v-10", e=2.5) + T(143, 156, "Training", 17, 700) + T(328, 156, "Test", 17, 700) + T(328, 46, "Never shown", 16)
def securite(): return R(12, 26, 128, 128) + R(12, 26, 128, 22, CIEL, 6) + P("M28 66h94M28 82h78", CIEL, 5) + R(24, 96, 104, 44, JAUNE, 5) + T(76, 114, "Send me the", 15, 600) + T(76, 132, "client list", 15, 600) + F(146, 92, 172, 92) + B(178, 64, 82, 56, "Agent", NUIT, "#fff") + P("M264 92h20") + croix(300, 92, BLEU, 11) + R(324, 68, 62, 46, "#fff", 4) + P("M326 70l29 24 29-24") + tete(300, 156, 1) + T(76, 184, "Web page", 16) + T(300, 214, "A person says no", 16, 700)
def equite():
    g = lambda x, e: "".join((croix(x + (i % 5) * 31, 42 + (i // 5) * 32, NUIT, 8) if i in e else C(x + (i % 5) * 31, 42 + (i // 5) * 32, 9, CIEL, MOYEN)) for i in range(20))
    return g(30, (7,)) + g(244, (1, 5, 8, 12, 14, 18)) + P("M200 24v132", CIEL, 2) + T(92, 184, "1 error in 20", 17, 700) + T(306, 184, "6 errors in 20", 17, 700) + T(200, 216, "Invented figures", 15, c=GRIS)
def emploi(): return "".join(tete(34 + i * 44, 92, .85, h=JAUNE if i == 0 else CIEL) for i in range(4)) + T(100, 160, "1 worker in 4", 17, 700) + T(100, 182, "has some exposure", 16) + P("M206 20v176", CIEL, 2) + "".join(R(228 + (i % 2) * 78, 30 + (i // 2) * 36, 72, 30, JAUNE if i in (1, 4) else CLAIR, 5) for i in range(6)) + T(303, 160, "One job,", 17, 700) + T(303, 182, "several tasks", 16)
def auteurs(): return P("M16 40q24-10 46 2 22-12 46-2v56q-24-10-46 2-22-12-46-2zM62 42v56", ENCRE, 2.5, CLAIR) + R(128, 32, 78, 64, "#fff", 4) + C(184, 50, 7, JAUNE) + P("M132 94l24-34 16 20 10-10 20 24z", ENCRE, 1.5, MOYEN) + P("M74 180V130l40-8v50", ENCRE, 4) + C(66, 181, 9, ENCRE) + C(106, 173, 9, ENCRE) + F(216, 106, 292, 106) + C(252, 106, 21, JAUNE) + T(252, 115, "?", 26, 800) + B(298, 76, 90, 60, "Model", NUIT, "#fff") + T(252, 156, "Permission?", 17, 700)

if __name__ == "__main__":
    (DATA / "dessins").mkdir(exist_ok=True)
    for n in json.loads((DATA / "notions.json").read_text(encoding="utf-8")):
        f = Path(n["dessin"]["fichier"]); s = globals()[f.stem.replace("-", "_")]()
        (DATA / f).write_text(f'<svg viewBox="0 0 400 230" xmlns="http://www.w3.org/2000/svg">{s}</svg>\n', encoding="utf-8")
    print(len(list((DATA / "dessins").glob("*.svg"))), "dessins")
