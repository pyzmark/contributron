import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection

# ── Projection ────────────────────────────────────────────────────────────────
# Cavalier oblique projection: x-axis goes right, y-axis goes up,
# z-axis goes up-right at 45°.  Tweak AX/AY to change the "depth" angle.
AX, AY = 0.5, 0.3   # oblique axis unit vector (controls the 3D feel)

def proj(x, y, z):
    """Map (x, y, z) → 2-D (px, py)."""
    px = x + z * AX
    py = y + z * AY
    return px, py

# ── Configuration ─────────────────────────────────────────────────────────────
RANGE   = 5          # axes run from -RANGE to +RANGE
COLORS  = dict(x="#4DA6FF", y="#5CBF5C", z="#E84040")   # blue / green / red
LABELS  = dict(
    x=("Editors", "Contributors"),
    y=("Low Touch", "High Touch"),
    z=("Manual",   "Automated"),
)

# ── Plot a point ──────────────────────────────────────────────────────────────
def plot_axes(vx, vy, vz, title=""):
    """
    Render the 3-axis cube diagram for values (vx, vy, vz) in [-RANGE, RANGE].
    """
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    R = RANGE

    # ── Cube corners ─────────────────────────────────────────────────────────
    # Build all 8 corners of the bounding cube
    corners = {}
    for xi in (-R, R):
        for yi in (-R, R):
            for zi in (-R, R):
                corners[(xi, yi, zi)] = proj(xi, yi, zi)

    # Edges: pairs of corners differing in exactly one coordinate
    cube_edges = []
    keys = list(corners.keys())
    for i, k1 in enumerate(keys):
        for k2 in keys[i+1:]:
            diff = sum(a != b for a, b in zip(k1, k2))
            if diff == 1:
                cube_edges.append((k1, k2))

    for (k1, k2) in cube_edges:
        p1, p2 = corners[k1], corners[k2]
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                color="#999999", lw=0.8, ls="--", zorder=1)

    # ── Axes ─────────────────────────────────────────────────────────────────
    # X axis (blue, Editors ↔ Contributors)
    p_xn, p_xp = proj(-R, 0, 0), proj(R, 0, 0)
    ax.annotate("", xy=p_xp, xytext=p_xn,
                arrowprops=dict(arrowstyle="-", color=COLORS["x"], lw=2))
    ax.plot([p_xn[0], p_xp[0]], [p_xn[1], p_xp[1]],
            color=COLORS["x"], lw=2, zorder=3)

    # Y axis (green, Low Touch ↔ High Touch)
    p_yn, p_yp = proj(0, -R, 0), proj(0, R, 0)
    ax.plot([p_yn[0], p_yp[0]], [p_yn[1], p_yp[1]],
            color=COLORS["y"], lw=2, zorder=3)

    # Z axis (red, Manual ↔ Automated)
    p_zn, p_zp = proj(0, 0, -R), proj(0, 0, R)
    ax.plot([p_zn[0], p_zp[0]], [p_zn[1], p_zp[1]],
            color=COLORS["z"], lw=2, zorder=3)

    # Axis labels
    offset = 0.6
    ax.text(*proj(-R - offset, 0, 0), LABELS["x"][0],
            ha="right", va="center", fontsize=10)
    ax.text(*proj( R + offset, 0, 0), LABELS["x"][1],
            ha="left",  va="center", fontsize=10)
    ax.text(*proj(0, -R - offset, 0), LABELS["y"][0],
            ha="center", va="top",    fontsize=10)
    ax.text(*proj(0,  R + offset, 0), LABELS["y"][1],
            ha="center", va="bottom", fontsize=10)
    ax.text(*proj(0, 0, -R - offset), LABELS["z"][0],
            ha="right", va="top",    fontsize=10)
    ax.text(*proj(0, 0,  R + offset), LABELS["z"][1],
            ha="left",  va="bottom", fontsize=10)

    # ── Key points for the construction box ──────────────────────────────────
    O   = proj(0,   0,   0)     # origin
    Fx  = proj(vx,  0,   0)     # foot on X axis
    Fy  = proj(0,   vy,  0)     # foot on Y axis
    Fz  = proj(0,   0,   vz)    # foot on Z axis
    Fxy = proj(vx,  vy,  0)     # corner on XY plane (no Z)
    Fxz = proj(vx,  0,   vz)    # corner on XZ plane (no Y)
    Fyz = proj(0,   vy,  vz)    # corner on YZ plane (no X)
    P   = proj(vx,  vy,  vz)    # the point itself

    # ── Shading: all 6 faces of the construction box ─────────────────────────
    # Each face is a parallelogram. With oblique projection faces overlap,
    # and the alpha layering naturally darkens shared regions — reinforcing 3D.
    faces = [
        [O,   Fx,  Fxy, Fy ],   # Z=0  floor
        [Fz,  Fxz, P,   Fyz],   # Z=vz ceiling
        [O,   Fx,  Fxz, Fz ],   # Y=0  back wall
        [Fy,  Fxy, P,   Fyz],   # Y=vy front wall
        [O,   Fy,  Fyz, Fz ],   # X=0  left wall
        [Fx,  Fxy, P,   Fxz],   # X=vx right wall
    ]
    for face in faces:
        ax.add_patch(Polygon(np.array(face), closed=True,
                             facecolor="#bbbbbb", edgecolor="none",
                             alpha=0.18, zorder=2))

    # ── All 12 edges of the construction box, color-coded by axis ─────────────
    box_style = dict(lw=1.1, ls="--", zorder=3)

    # Edges parallel to X (blue)
    ax.plot([O[0],   Fx[0]],  [O[1],   Fx[1]],  color=COLORS["x"], **box_style)
    ax.plot([Fy[0],  Fxy[0]], [Fy[1],  Fxy[1]], color=COLORS["x"], **box_style)
    ax.plot([Fz[0],  Fxz[0]], [Fz[1],  Fxz[1]], color=COLORS["x"], **box_style)
    ax.plot([Fyz[0], P[0]],   [Fyz[1], P[1]],   color=COLORS["x"], **box_style)

    # Edges parallel to Y (green)
    ax.plot([O[0],   Fy[0]],  [O[1],   Fy[1]],  color=COLORS["y"], **box_style)
    ax.plot([Fx[0],  Fxy[0]], [Fx[1],  Fxy[1]], color=COLORS["y"], **box_style)
    ax.plot([Fz[0],  Fyz[0]], [Fz[1],  Fyz[1]], color=COLORS["y"], **box_style)
    ax.plot([Fxz[0], P[0]],   [Fxz[1], P[1]],   color=COLORS["y"], **box_style)

    # Edges parallel to Z (red)
    ax.plot([O[0],   Fz[0]],  [O[1],   Fz[1]],  color=COLORS["z"], **box_style)
    ax.plot([Fx[0],  Fxz[0]], [Fx[1],  Fxz[1]], color=COLORS["z"], **box_style)
    ax.plot([Fy[0],  Fyz[0]], [Fy[1],  Fyz[1]], color=COLORS["z"], **box_style)
    ax.plot([Fxy[0], P[0]],   [Fxy[1], P[1]],   color=COLORS["z"], **box_style)

    # ── The point ─────────────────────────────────────────────────────────────
    ax.plot(*P, "o", color="black", ms=7, zorder=5)

    # ── Tick marks on axes ────────────────────────────────────────────────────
    tick_len = 0.15
    for v in range(-R, R+1):
        if v == 0:
            continue
        # x ticks
        p = proj(v, 0, 0)
        ax.plot([p[0], p[0]], [p[1]-tick_len, p[1]+tick_len],
                color=COLORS["x"], lw=0.8, zorder=3)
        # y ticks
        p = proj(0, v, 0)
        ax.plot([p[0]-tick_len, p[0]+tick_len], [p[1], p[1]],
                color=COLORS["y"], lw=0.8, zorder=3)
        # z ticks (along oblique axis)
        p = proj(0, 0, v)
        ax.plot([p[0]-tick_len*AX, p[0]+tick_len*AX],
                [p[1]-tick_len*AY, p[1]+tick_len*AY],
                color=COLORS["z"], lw=0.8, zorder=3)

    if title:
        ax.set_title(title, fontsize=12, pad=10)

    plt.tight_layout()
    return fig

# ── Entry point ───────────────────────────────────────────────────────────────
def get_value(prompt, axis_name):
    """Prompt the user for a value in [-5, 5], re-asking on bad input."""
    while True:
        raw = input(prompt).strip()
        try:
            v = float(raw)
            if -5 <= v <= 5:
                return v
            print(f"  ✗  {axis_name} must be between -5 and 5. Try again.")
        except ValueError:
            print(f"  ✗  Please enter a number (e.g. 3 or -1.5).")

if __name__ == "__main__":
    print("\n── 3-Axis Plot ─────────────────────────────────────────────")
    print("  Enter a value between -5 and 5 for each axis.\n")

    X_VALUE = get_value(f"  Editors (−5) ←→ Contributors (+5)  : ", "X")
    Y_VALUE = get_value(f"  Low Touch (−5) ←→ High Touch (+5)  : ", "Y")
    Z_VALUE = get_value(f"  Manual (−5)   ←→ Automated  (+5)  : ", "Z")

    print(f"\n  Plotting ({X_VALUE}, {Y_VALUE}, {Z_VALUE}) …\n")

    fig = plot_axes(X_VALUE, Y_VALUE, Z_VALUE,
                    title=f"Editors/Contributors: {X_VALUE}  |  Touch: {Y_VALUE}  |  Manual/Auto: {Z_VALUE}")
    plt.savefig("axes_plot.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("  Saved to axes_plot.png")