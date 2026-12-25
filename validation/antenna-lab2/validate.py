"""Validation of Antenna Lab 2 against NEC-2 (PyNEC). Writes validation.csv.
pip install PyNEC numpy ; python validate.py [other_html]"""
import json, subprocess, sys, csv, math, os
import numpy as np, PyNEC
F = 145.0; LAM = 299.792458 / F; A = 0.0008
def w(p, q, n, a=A): return dict(p=p, q=q, n=n, a=a)
def z(L, n=20, x=0, c=0): return w((x, 0, c - L / 2), (x, 0, c + L / 2), n)
def loop(pts, n, x=0): return [w((x,) + pts[i], (x,) + pts[(i + 1) % len(pts)], n) for i in range(len(pts))]
sq = lambda s: [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
s3 = 0.35
rad = lambda L, dz: [w((0, 0, 0), (L * c, L * s, dz), 12) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]
CASES = [  # name, wires (wavelengths), feed, ground
 ("Half-wave dipole", [z(.47)], (0, 0, 0), "free"),
 ("Short dipole, 0.1 wl", [z(.1, 10)], (0, 0, 0), "free"),
 ("Dipole, 1.25 wl", [z(1.25, 50)], (0, 0, 0), "free"),
 ("Off-center-fed dipole", [w((0, 0, -.16), (0, 0, 0), 8), w((0, 0, 0), (0, 0, .32), 16)], (0, 0, 0), "free"),
 ("V dipole, 90 deg", [w((0, 0, 0), (.166, 0, .166), 12), w((0, 0, 0), (-.166, 0, .166), 12)], (0, 0, 0), "free"),
 ("Inverted V, 0.66 wl", [w((0, 0, .25), (.216, 0, 0), 16), w((0, 0, .25), (-.216, 0, 0), 16)], (0, 0, .25), "free"),
 ("Folded dipole", [w((0, 0, -.235), (0, 0, .235), 24), w((0, 0, .235), (.015, 0, .235), 2), w((.015, 0, .235), (.015, 0, -.235), 24), w((.015, 0, -.235), (0, 0, -.235), 2)], (0, 0, 0), "free"),
 ("Two-element Yagi", [z(.47), z(.5, 20, -.2)], (0, 0, 0), "free"),
 ("Three-element Yagi", [z(.51, 20, -.25), z(.47), z(.44, 20, .15)], (0, 0, 0), "free"),
 ("Five-element Yagi", [z(.482, 20, -.2), z(.47), z(.428, 20, .2), z(.424, 20, .4), z(.428, 20, .6)], (0, 0, 0), "free"),
 ("Square loop, 1 wl", [w((x1, 0, z1), (x2, 0, z2), 12) for (x1, z1), (x2, z2) in zip(sq(.25), sq(.25)[1:] + sq(.25)[:1])], (0, 0, -.125), "free"),
 ("Delta loop", [w(a, b, 14) for a, b in (((0, -s3 / 2, 0), (0, s3 / 2, 0)), ((0, s3 / 2, 0), (0, 0, s3 * .866)), ((0, 0, s3 * .866), (0, -s3 / 2, 0)))], (0, 0, 0), "free"),
 ("Two-element quad", loop(sq(.255), 12) + loop(sq(.27), 12, -.18), (0, 0, -.1275), "free"),
 ("Top- and bottom-loaded dipole", [z(.3, 14)] + [w((0, 0, h), (d, 0, h), 5) for h in (.15, -.15) for d in (.08, -.08)], (0, 0, 0), "free"),
 ("Ground plane, 4 sloping radials", [w((0, 0, 0), (0, 0, .24), 12)] + rad(.17, -.17), (0, 0, 0), "free"),
 ("Horizontal dipole over PEC, 0.25 wl", [w((-.235, 0, .25), (.235, 0, .25), 20)], (0, 0, .25), "pec"),
 ("Quarter-wave monopole on PEC", [w((0, 0, 0), (0, 0, .235), 12)], (0, 0, 0), "pec"),
 ("5/8-wave monopole on PEC", [w((0, 0, 0), (0, 0, .625), 26)], (0, 0, 0), "pec"),
 ("Inverted L on PEC", [w((0, 0, 0), (0, 0, .12), 8), w((0, 0, .12), (.13, 0, .12), 8)], (0, 0, 0), "pec"),
 ("Top-hat monopole on PEC", [w((0, 0, 0), (0, 0, .12), 10)] + [w((0, 0, .12), (.06 * c, .06 * s, .12), 4) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))], (0, 0, 0), "pec"),
]
def lab(m, html=None):
    js = [dict(f=F, ground=g, feed=[v * LAM for v in fd], wires=[dict(zip(("x1", "y1", "z1", "x2", "y2", "z2"), [v * LAM for v in q["p"] + q["q"]]), radius=q["a"] * LAM, nseg=q["n"] * m) for q in ws]) for _, ws, fd, g in CASES]
    json.dump(js, open("_in.json", "w")); subprocess.run(["node", "solve.js", "_in.json", "_out.json"] + ([html] if html else []), check=True)
    r = json.load(open("_out.json")); os.remove("_in.json"); os.remove("_out.json"); return r
def nec(ws, feed, ground, m):
    """The gap sits on a node of the lab model. NEC-2 excites a segment, so a wire fed at
    its middle gets an odd count; at a junction or at ground the adjacent segment is fed."""
    c = PyNEC.nec_context(); g = c.get_geometry(); best = (9,); fd = np.array(feed)
    for t, q in enumerate(ws, 1):
        p, e = np.array(q["p"], float), np.array(q["q"], float); n = q["n"] * m
        n += 1 - n % 2 if np.linalg.norm((p + e) / 2 - fd) < 1e-9 else 0
        g.wire(t, n, *(p * LAM), *(e * LAM), q["a"] * LAM, 1.0, 1.0)
        for s in range(n):
            d = np.linalg.norm(p + (e - p) * (s + .5) / n - fd)
            if d < best[0] - 1e-9: best = (d, t, s + 1)
    pec = ground == "pec"; c.geometry_complete(1 if pec else 0); c.gn_card(1 if pec else -1, 0, 0, 0, 0, 0, 0, 0)
    c.ex_card(0, best[1], best[2], 0, 1.0, 0, 0, 0, 0, 0); c.fr_card(0, 1, F, 0)
    c.rp_card(0, 46 if pec else 91, 180, 0, 5, 0, 1, 0, 0, 2, 2, 0, 0)
    G = np.array(c.get_radiation_pattern(0).get_gain()); G = G.reshape(-1, 46 if pec else 91) if G.shape[0] == 180 or G.ndim == 1 else G.T
    j, i = np.unravel_index(G.argmax(), G.shape); th = np.radians(np.arange(G.shape[1]) * 2.); wt = np.sin(th); wt[[0, -1]] *= .5
    agt = (10 ** (G / 10) * wt).sum() * np.radians(2) ** 2 / (4 * np.pi)
    return c.get_input_parameters(0).get_impedance()[0], float(G.max()) - 10 * math.log10(agt), float(G[j, i] - G[(j + 90) % 180, i]), agt
if __name__ == "__main__":
    gam = lambda Z: (Z - 50) / (Z + 50); html = sys.argv[1] if len(sys.argv) > 1 else None
    L1, L3 = lab(1, html), lab(3, html); rows = []
    print(f"{'antenna':36s}{'lab':>16s}{'lab x3':>16s}{'NEC-2 x3':>16s} dZ%  dZ3% |dG| dD  dFB  AGT  ms")
    for k, (name, ws, fd, g) in enumerate(CASES):
        Z, D, fb, a = nec(ws, fd, g, 3); q, r = complex(L1[k]["R"], L1[k]["X"]), complex(L3[k]["R"], L3[k]["X"]); s = lambda v: f"{v.real:.1f}{v.imag:+.1f}j"
        row = dict(antenna=name, ground=g, unknowns=L1[k]["N"], R_lab=q.real, X_lab=q.imag, R_lab_fine=r.real, X_lab_fine=r.imag, R_nec2=Z.real, X_nec2=Z.imag, dZ_pct=100 * abs(q - Z) / abs(Z), dZ_fine_pct=100 * abs(r - Z) / abs(Z), dGamma=abs(gam(q) - gam(Z)), dGamma_fine=abs(gam(r) - gam(Z)), D_lab=L1[k]["D"], D_nec2=D, FB_lab=L1[k]["fb"], FB_nec2=fb, AGT_lab=L1[k]["agt"], AGT_nec2=a, ms=L1[k]["ms"])
        rows.append(row); print(f"{name:36s}{s(q):>16s}{s(r):>16s}{s(Z):>16s} {row['dZ_pct']:5.1f} {row['dZ_fine_pct']:5.1f} {row['dGamma']:.3f} {L1[k]['D']-D:+.2f} {L1[k]['fb']-fb:+.1f} {L1[k]['agt'] or 0:.3f} {a:.3f} {L1[k]['ms']:.0f}")
    if not html:
        o = csv.DictWriter(open("validation.csv", "w", newline=""), rows[0].keys()); o.writeheader(); o.writerows({c: round(v, 4) if isinstance(v, float) else v for c, v in r.items()} for r in rows)
    for c in ("dZ_pct", "dZ_fine_pct", "dGamma", "dGamma_fine"): v = [r[c] for r in rows]; print(c, "median %.3f max %.3f" % (np.median(v), max(v)))
    print("dD max %.3f dB" % max(abs(r["D_lab"] - r["D_nec2"]) for r in rows))
