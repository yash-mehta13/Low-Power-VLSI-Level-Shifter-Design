#!/usr/bin/env python3
"""Draw docs/images/stacking_principle.svg (single vs. stacked OFF NMOS).

Usage: python3 analysis/make_stacking_diagram.py docs/images/stacking_principle.svg
"""
import sys
L = []
def line(x1,y1,x2,y2,c="#111827",w=2): L.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')
def text(x,y,s,anchor="start",c="#111827",bold=False,size=14):
    L.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{size}"{" font-weight=\"bold\"" if bold else ""}>{s}</text>')
def nmos(cx, cy, gate_to):
    line(cx, cy-25, cx, cy+25)               # channel
    line(cx-10, cy-22, cx-10, cy+22)         # gate plate
    line(cx-10, cy, gate_to, cy)             # gate lead
    line(cx, cy-20, cx+30, cy-20); line(cx+30, cy-20, cx+30, cy-60)   # drain
    line(cx, cy+20, cx+30, cy+20); line(cx+30, cy+20, cx+30, cy+60)   # source
    L.append(f'<path d="M{cx+12},{cy+15} L{cx+22},{cy+20} L{cx+12},{cy+25} z" fill="#111827"/>')
def gnd(x, y):
    line(x-15, y, x+15, y); line(x-9, y+7, x+9, y+7); line(x-3, y+14, x+3, y+14)

W, H = 780, 470
# left: single device
nmos(200, 200, 140)
line(230, 140, 230, 90); text(238, 95, "V_DD (drain)")
line(230, 260, 230, 320); gnd(230, 320)
text(132, 195, "0 V", "end")
text(242, 262, "N  (W, m = 1)")
text(200, 40, "Single OFF device", "middle", bold=True, size=16)
text(200, 372, "V_GS = 0,  V_DS = V_DD", "middle", c="#374151")
text(200, 392, "full subthreshold leakage", "middle", c="#374151")
# arrow
line(355, 205, 440, 205, c="#0f766e", w=3)
L.append('<path d="M440,197 L456,205 L440,213 z" fill="#0f766e"/>')
text(405, 192, "split + stack", "middle", c="#0f766e", size=13)
# right: stacked pair
nmos(580, 150, 520)
nmos(580, 270, 520)
line(520, 150, 520, 270)
text(512, 214, "0 V", "end")
line(610, 90, 610, 60); text(618, 66, "V_DD (drain)")
line(610, 330, 610, 350); gnd(610, 350)
L.append('<circle cx="610" cy="210" r="5" fill="#0f766e"/>')
line(610, 210, 640, 210, c="#0f766e")
text(646, 215, "V_x &gt; 0", c="#0f766e", bold=True)
text(648, 155, "N_top (m = 2)")
text(648, 275, "N_bot (m = 2)")
text(600, 40, "Two stacked OFF devices", "middle", bold=True, size=16)
# mechanism
text(W/2, 418, "The intermediate node V_x charges up, so the top device sees  V_GS = −V_x &lt; 0,", "middle", c="#0f766e")
text(W/2, 438, "a smaller V_DS (less DIBL) and V_SB = V_x (body effect raises V_th).", "middle", c="#0f766e")
text(W/2, 460, "Result: stack leakage ≪ single-device leakage", "middle", c="#0f766e", bold=True)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+5}" width="{W}" height="{H+5}" '
       f'font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H+5}" fill="#ffffff"/>' + "".join(L) + "</svg>\n")
open(sys.argv[1], "w").write(svg)
