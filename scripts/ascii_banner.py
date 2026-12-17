#!/usr/bin/env python3
"""Genera assets/ascii-banner.svg: una terminal con arte ASCII animado.

- Toroide 3D en ASCII que gira (cuadros pre-renderizados y alternados con CSS).
- Nombre en ASCII con brillo de color en movimiento y un "glitch" periódico.
- Bloque de info estilo neofetch que se escribe letra por letra.
- Estrellas ASCII que parpadean de fondo.

Solo usa la librería estándar. Ejecuta:  python3 scripts/ascii_banner.py
"""
from __future__ import annotations

import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "ascii-banner.svg"

W, H = 960, 580
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"

# Paleta (tokyonight, combina con las tarjetas de estadísticas del README)
BG = "#0d1117"
PANEL = "#161b22"
DIM = "#3b4261"
MID = "#7aa2f7"
BRIGHT = "#7dcfff"
HOT = "#bb9af7"
GREEN = "#9ece6a"
YELLOW = "#e0af68"
TEXT = "#c0caf5"
MUTED = "#565f89"

BANNER = [
    r"    ____  ____  _______    _   __   ____  ____  __  _____________  ____ ",
    r"   / __ )/ __ \/  _/   |  / | / /  / __ \/ __ \/  |/  / ____/ __ \/ __ \ ",
    r"  / __  / /_/ // // /| | /  |/ /  / /_/ / / / / /|_/ / __/ / /_/ / / / /",
    r" / /_/ / _, _// // ___ |/ /|  /  / _, _/ /_/ / /  / / /___/ _, _/ /_/ / ",
    r"/_____/_/ |_/___/_/  |_/_/ |_/  /_/ |_|\____/_/  /_/_____/_/ |_|\____/  ",
]

INFO = [
    ("brian", "@dev-brian", None),
    ("-" * 26, "", None),
    ("Carrera", "Ing. en Desarrollo y Gestión de Software (UTT)", None),
    ("Rol", "Full Stack · Móvil · Cloud", None),
    ("Frontend", "React · TypeScript · Tailwind · Flutter", None),
    ("Backend", "Python · Django · FastAPI · Flask · SQL", None),
    ("Cloud", "Firebase · AWS EC2 · Docker · GitHub Actions", None),
    ("IA", "LLM local con Ollama integrado a Moodle", None),
    ("Logro", "2.º lugar hackathon UTT 2025 · Scrum Master", None),
    ("Estado", "Buscando estadía Ene–Abr 2027", None),
]

# ---------------------------------------------------------------- toroide
DONUT_COLS, DONUT_ROWS, FRAMES, PERIOD = 46, 22, 36, 4.8
LUM = ".,-~:;=!*#$@"


def donut_frame(a: float, b: float) -> list[list[tuple[str, int]]]:
    """Devuelve una rejilla de (caracter, nivel 0..2) para los ángulos a, b."""
    grid = [[(" ", 0)] * DONUT_COLS for _ in range(DONUT_ROWS)]
    zbuf = [[0.0] * DONUT_COLS for _ in range(DONUT_ROWS)]
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    r1, r2, k2 = 1.0, 2.0, 5.0
    k1x = DONUT_COLS * k2 * 3 / (8 * (r1 + r2)) * 0.82
    k1y = k1x * 0.55  # las celdas son más altas que anchas
    th = 0.0
    while th < 2 * math.pi:
        ct, st = math.cos(th), math.sin(th)
        ph = 0.0
        while ph < 2 * math.pi:
            cp, sp = math.cos(ph), math.sin(ph)
            cx, cy = r2 + r1 * ct, r1 * st
            x = cx * (cb * cp + sa * sb * sp) - cy * ca * sb
            y = cx * (sb * cp - sa * cb * sp) + cy * ca * cb
            z = k2 + ca * cx * sp + cy * sa
            ooz = 1 / z
            xp = int(DONUT_COLS / 2 + k1x * ooz * x)
            yp = int(DONUT_ROWS / 2 - k1y * ooz * y)
            lum = cp * ct * sb - ca * ct * sp - sa * st + cb * (sa * ct * sp - ca * st)
            if 0 <= xp < DONUT_COLS and 0 <= yp < DONUT_ROWS and ooz > zbuf[yp][xp]:
                zbuf[yp][xp] = ooz
                li = max(0, int(lum * 8))
                li = min(li, len(LUM) - 1)
                level = 0 if li < 4 else (1 if li < 8 else 2)
                grid[yp][xp] = (LUM[li], level)
            ph += 0.02
        th += 0.07
    return grid


# ---------------------------------------------------------------- SVG
def text_row(x: float, y: float, s: str, cw: float, cls: str) -> str:
    s = s.rstrip()
    if not s.strip():
        return ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" textLength="{len(s) * cw:.1f}" '
        f'lengthAdjust="spacingAndGlyphs">{escape(s)}</text>'
    )


def build() -> str:
    rnd = random.Random(7)
    out: list[str] = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Brian Romero: terminal con arte ASCII animado">'
    )
    frame_pct = 100 / FRAMES
    out.append(
        "<style>"
        f"text{{font-family:{FONT};white-space:pre;font-variant-ligatures:none;font-feature-settings:'liga' 0,'calt' 0}}"
        f".d0{{fill:{DIM};font-size:12px}}.d1{{fill:{MID};font-size:12px}}.d2{{fill:{BRIGHT};font-size:12px}}"
        f".fr{{opacity:0;animation:fr {PERIOD}s step-end infinite}}"
        f"@keyframes fr{{0%{{opacity:1}}{frame_pct:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
        f".bn{{font-size:17px;font-weight:700}}"
        f".gl{{animation:gl 7s steps(1) infinite}}"
        f".gr{{fill:#f7768e;opacity:0;animation:gr 7s steps(1) infinite}}"
        f".gc{{fill:{BRIGHT};opacity:0;animation:gc 7s steps(1) infinite}}"
        "@keyframes gl{0%,88%,100%{transform:none}89%{transform:translate(-3px,0)}91%{transform:translate(4px,1px)}93%{transform:none}95%{transform:translate(-2px,-1px)}96%{transform:none}}"
        "@keyframes gr{0%,88%,94%,100%{opacity:0;transform:none}89%{opacity:.8;transform:translate(5px,0)}92%{opacity:.6;transform:translate(-4px,0)}}"
        "@keyframes gc{0%,88%,94%,100%{opacity:0;transform:none}90%{opacity:.8;transform:translate(-5px,0)}93%{opacity:.6;transform:translate(3px,0)}}"
        f".k{{fill:{HOT};font-size:14px;font-weight:700}}.v{{fill:{TEXT};font-size:14px}}"
        f".u{{fill:{GREEN};font-size:15px;font-weight:700}}.h{{fill:{HOT};font-size:15px;font-weight:700}}"
        f".m{{fill:{MUTED};font-size:14px}}.st{{fill:{MUTED};font-size:12px;animation:tw 3s ease-in-out infinite}}"
        "@keyframes tw{0%,100%{opacity:0}50%{opacity:.9}}"
        f".cur{{fill:{GREEN};animation:bl 1s steps(1) infinite}}@keyframes bl{{0%{{opacity:1}}50%{{opacity:0}}}}"
        f".ti{{fill:{MUTED};font-size:13px}}"
        "</style>"
    )
    # Fondo y ventana
    out.append(
        f'<defs><linearGradient id="sh" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox" spreadMethod="repeat">'
        f'<stop offset="0" stop-color="{MID}"/><stop offset=".35" stop-color="{HOT}"/>'
        f'<stop offset=".5" stop-color="#ffffff"/><stop offset=".65" stop-color="{BRIGHT}"/>'
        f'<stop offset="1" stop-color="{MID}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>'
        f'</linearGradient>'
        f'</defs>'
    )
    out.append(f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>')
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="#30363d"/>')
    out.append(f'<path d="M0 14a14 14 0 0 1 14-14h{W - 28}a14 14 0 0 1 14 14v22H0z" fill="{PANEL}"/>')
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        out.append(f'<circle cx="{22 + i * 20}" cy="18" r="6" fill="{c}"/>')
    out.append(f'<text x="{W / 2}" y="23" text-anchor="middle" class="ti">brian@dev-brian: ~ — zsh</text>')

    # Estrellas que parpadean
    for _ in range(46):
        x, y = rnd.uniform(16, W - 16), rnd.uniform(56, H - 14)
        if 30 < x < 400 and 200 < y < 540:  # deja libre el toroide
            continue
        if 400 < x < 950 and 215 < y < 540:  # y el bloque de info
            continue
        if 50 < y < 215 and 80 < x < 880:  # y el nombre
            continue
        ch = rnd.choice(".+*·'")
        out.append(
            f'<text x="{x:.0f}" y="{y:.0f}" class="st" style="animation-delay:-{rnd.uniform(0, 3):.2f}s;'
            f'animation-duration:{rnd.uniform(2, 5):.2f}s">{escape(ch)}</text>'
        )

    # Banner con brillo y glitch
    bcw = 10.6
    bx = (W - len(BANNER[0]) * bcw) / 2
    by = 82
    lh = 19

    def banner_group(cls: str, fill: str) -> str:
        rows = "".join(text_row(bx, by + i * lh, r, bcw, "bn") for i, r in enumerate(BANNER))
        return f'<g class="{cls}" fill="{fill}">{rows}</g>'

    out.append(banner_group("gr", "#f7768e"))
    out.append(banner_group("gc", BRIGHT))
    out.append(banner_group("gl", "url(#sh)"))

    # Prompt
    py = by + len(BANNER) * lh + 22
    out.append(
        f'<text x="{bx:.1f}" y="{py}" class="m"><tspan fill="{GREEN}">➜</tspan> <tspan fill="{BRIGHT}">~</tspan> '
        f'neofetch --ascii toroide.c</text>'
    )

    # Toroide: FRAMES cuadros, cada uno en 3 capas de brillo
    dcw, dlh = 7.2, 13.2
    dx, dy = 48, 236
    out.append('<g aria-hidden="true">')
    for f in range(FRAMES):
        t = f / FRAMES
        grid = donut_frame(1.0 + 2 * math.pi * t, 2 * math.pi * t * 0.5 * 2)
        delay = -PERIOD + f * PERIOD / FRAMES
        parts = []
        for level in range(3):
            for r, row in enumerate(grid):
                s = "".join(ch if lv == level and ch != " " else " " for ch, lv in row)
                parts.append(text_row(dx, dy + r * dlh, s, dcw, f"d{level}"))
        out.append(f'<g class="fr" style="animation-delay:{delay:.3f}s">{"".join(parts)}</g>')
    out.append("</g>")

    # Info estilo neofetch, con efecto de tecleo
    ix, iy, ilh, icw = 420, 244, 27, 8.6
    begin = 0.4
    for i, (k, v, _) in enumerate(INFO):
        y = iy + i * ilh
        if i == 0:
            body = f'<tspan class="u">{escape(k)}</tspan><tspan class="h">{escape(v)}</tspan>'
            n = len(k) + len(v)
        elif i == 1:
            body = f'<tspan class="m">{escape(k)}</tspan>'
            n = len(k)
        else:
            body = f'<tspan class="k">{escape(k)}</tspan><tspan class="v">: {escape(v)}</tspan>'
            n = len(k) + 2 + len(v)
        dur = max(0.2, n * 0.009)
        steps = ";".join(f"{j * icw:.1f}" for j in range(n + 1)) + ";520"
        out.append(
            f'<clipPath id="c{i}"><rect x="{ix - 2}" y="{y - 18}" height="26" width="0">'
            f'<animate attributeName="width" values="{steps}" dur="{dur:.2f}s" begin="{begin:.2f}s" '
            f'fill="freeze" calcMode="discrete"/></rect></clipPath>'
        )
        out.append(f'<text x="{ix}" y="{y}" clip-path="url(#c{i})">{body}</text>')
        begin += dur + 0.08

    # Bloques de color y cursor
    cy = iy + len(INFO) * ilh + 4
    for j, c in enumerate((DIM, "#f7768e", GREEN, YELLOW, MID, HOT, BRIGHT, TEXT)):
        out.append(
            f'<rect x="{ix + j * 30}" y="{cy}" width="26" height="14" rx="2" fill="{c}" opacity="0">'
            f'<animate attributeName="opacity" to="1" dur=".3s" begin="{begin + j * 0.06:.2f}s" fill="freeze"/></rect>'
        )
    out.append(
        f'<text x="{bx:.1f}" y="{H - 20}" class="m"><tspan fill="{GREEN}">➜</tspan> '
        f'<tspan fill="{BRIGHT}">~</tspan> </text>'
        f'<rect x="{bx + 42:.1f}" y="{H - 33}" width="9" height="17" class="cur"/>'
    )
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    svg = build()
    OUT.write_text(svg, encoding="utf-8")
    print(f"{OUT} ({len(svg) / 1024:.0f} KB)")
