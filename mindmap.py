import os
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from pyvis.network import Network

# ── Colour palette ────────────────────────────────────────────────
BRANCH_COLORS = {
    "red":    {"node": "#E63946", "light": "#FF8A92", "dark": "#3D0A0E", "text": "#FFE0E2"},
    "blue":   {"node": "#4895EF", "light": "#89C4FF", "dark": "#0A1E3D", "text": "#D6EAFF"},
    "green":  {"node": "#2DC653", "light": "#7EEEA0", "dark": "#0A2E14", "text": "#CFFADB"},
    "purple": {"node": "#9B5DE5", "light": "#C99BFF", "dark": "#250A40", "text": "#EDD5FF"},
    "orange": {"node": "#FF6B35", "light": "#FFAA80", "dark": "#3D1500", "text": "#FFE4D6"},
    "teal":   {"node": "#00B4D8", "light": "#70D9F0", "dark": "#002E3D", "text": "#C8F5FF"},
    "pink":   {"node": "#F72585", "light": "#FF80C0", "dark": "#3D0020", "text": "#FFD6EC"},
    "yellow": {"node": "#F9C74F", "light": "#FFE08A", "dark": "#3D2A00", "text": "#FFF5CC"},
}

BG      = "#0D1117"
SURFACE = "#161B22"
BORDER  = "#30363D"
TEXT    = "#E6EDF3"
MUTED   = "#8B949E"
CENTER  = "#FF6B35"


def _c(name: str) -> dict:
    return BRANCH_COLORS.get(name, BRANCH_COLORS["blue"])


# ══════════════════════════════════════════════════════════════════
#  INTERACTIVE MAP
# ══════════════════════════════════════════════════════════════════
def generate_interactive_map(data: dict) -> str:

    net = Network(
        height="780px",
        width="100%",
        bgcolor=BG,
        font_color=TEXT,
        directed=False,
    )

    # Physics — well spaced, not cramped
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "solver": "forceAtlas2Based",
        "forceAtlas2Based": {
          "gravitationalConstant": -120,
          "centralGravity": 0.008,
          "springLength": 180,
          "springConstant": 0.04,
          "damping": 0.4,
          "avoidOverlap": 1
        },
        "stabilization": {
          "enabled": true,
          "iterations": 300,
          "updateInterval": 25
        }
      },
      "nodes": {
        "borderWidth": 2,
        "borderWidthSelected": 4,
        "chosen": true,
        "shadow": {
          "enabled": true,
          "size": 12,
          "x": 0,
          "y": 0
        }
      },
      "edges": {
        "smooth": {
          "enabled": true,
          "type": "dynamic"
        },
        "shadow": false
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 100,
        "navigationButtons": true,
        "keyboard": true,
        "zoomView": true
      }
    }
    """)

    central = data.get("central_topic", "Main Topic")
    summary = data.get("summary", "")
    total   = data.get("total_concepts", "")

    # ── Central node ──────────────────────────────────────────────
    net.add_node(
        central,
        label=central,
        color={
            "background": "#FF6B35",
            "border":     "#FFAA80",
            "highlight":  {"background": "#FF8F60", "border": "#FFCC99"},
        },
        size=55,
        shape="ellipse",
        title=_tip_center(central, summary, total),
        font={"size": 20, "bold": True, "color": "#FFFFFF", "face": "arial"},
        borderWidth=3,
        mass=6,
        fixed={"x": False, "y": False},
    )

    for branch in data.get("branches", []):
        b_name  = branch.get("name", "Branch")
        b_color = branch.get("color", "blue")
        b_emoji = branch.get("emoji", "")
        b_imp   = int(branch.get("importance", 2))
        c       = _c(b_color)

        # Use plain ASCII label — no emoji in label (causes broken squares)
        b_label  = b_name
        b_size   = 40 if b_imp == 3 else 32 if b_imp == 2 else 26
        b_fsize  = 15 if b_imp == 3 else 13 if b_imp == 2 else 11
        b_border = 3 if b_imp == 3 else 2

        net.add_node(
            b_name,
            label=b_label,
            color={
                "background": c["node"],
                "border":     c["light"],
                "highlight":  {"background": c["light"], "border": "#FFFFFF"},
            },
            size=b_size,
            shape="box",
            title=_tip_branch(branch, c, b_emoji),
            font={"size": b_fsize, "bold": True, "color": "#FFFFFF", "face": "arial"},
            borderWidth=b_border,
            mass=3,
        )
        net.add_edge(
            central, b_name,
            color={"color": c["node"], "opacity": 0.9},
            width=4 if b_imp == 3 else 2.5,
            smooth={"enabled": True},
        )

        # ── Key point nodes ───────────────────────────────────────
        for i, kp in enumerate(branch.get("key_points", [])):
            nid   = f"kp__{b_name}__{i}"
            short = kp if len(kp) <= 32 else kp[:31] + "..."
            net.add_node(
                nid,
                label=short,
                color={
                    "background": c["dark"],
                    "border":     c["node"],
                    "highlight":  {"background": c["node"], "border": c["light"]},
                },
                size=18,
                shape="box",
                title=_tip_simple(kp, c["light"]),
                font={"size": 11, "color": c["text"], "face": "arial"},
                borderWidth=1,
                mass=1,
            )
            net.add_edge(
                b_name, nid,
                color={"color": c["node"], "opacity": 0.5},
                width=1.5,
            )

        # ── Sub-branch nodes ──────────────────────────────────────
        for sb in branch.get("sub_branches", []):
            sb_name  = sb.get("name", "")
            sb_label = sb_name
            sb_id    = f"sb__{b_name}__{sb_name}"
            sb_pts   = sb.get("points", [])

            pts_html = "".join(
                "<li style='margin:2px 0;color:" + c["text"] + ";font-size:11px;'>" + p + "</li>"
                for p in sb_pts
            )
            sb_tip = (
                "<div style='font-family:arial;padding:10px;"
                "background:" + SURFACE + ";border-radius:8px;max-width:240px;"
                "border:1px solid " + c["node"] + ";'>"
                "<b style='color:" + c["light"] + ";font-size:13px;'>" + sb_name + "</b>"
                "<ul style='padding-left:14px;margin:6px 0 0;'>" + pts_html + "</ul>"
                "</div>"
            )
            net.add_node(
                sb_id,
                label=sb_label,
                color={
                    "background": SURFACE,
                    "border":     c["node"],
                    "highlight":  {"background": c["dark"], "border": c["light"]},
                },
                size=22,
                shape="ellipse",
                title=sb_tip,
                font={"size": 11, "color": c["light"], "bold": True, "face": "arial"},
                borderWidth=2,
                mass=1,
            )
            net.add_edge(
                b_name, sb_id,
                color={"color": c["node"], "opacity": 0.55},
                width=2,
                dashes=[6, 3],
            )

            for j, pt in enumerate(sb_pts[:2]):
                pt_id  = f"pt__{sb_id}__{j}"
                pt_short = pt if len(pt) <= 28 else pt[:27] + "..."
                net.add_node(
                    pt_id,
                    label=pt_short,
                    color={
                        "background": BG,
                        "border":     c["node"] + "99",
                        "highlight":  {"background": c["dark"], "border": c["node"]},
                    },
                    size=14,
                    shape="dot",
                    title=_tip_simple(pt, c["light"]),
                    font={"size": 10, "color": MUTED, "face": "arial"},
                    borderWidth=1,
                    mass=0.5,
                )
                net.add_edge(
                    sb_id, pt_id,
                    color={"color": c["node"], "opacity": 0.3},
                    width=1,
                    dashes=[3, 5],
                )

        # ── Definition nodes ──────────────────────────────────────
        for term, defn in list(branch.get("definitions", {}).items())[:2]:
            nid    = f"def__{b_name}__{term}"
            d_label = "Def: " + (term if len(term) <= 16 else term[:15] + "...")
            d_tip  = (
                "<div style='font-family:arial;padding:10px;"
                "background:" + SURFACE + ";border-radius:8px;max-width:240px;"
                "border:1px solid #9B5DE5;'>"
                "<b style='color:#C99BFF;font-size:13px;'>" + term + "</b>"
                "<p style='color:#8B949E;margin:5px 0 0;font-size:11px;'>" + defn + "</p>"
                "</div>"
            )
            net.add_node(
                nid,
                label=d_label,
                color={
                    "background": "#1A0D30",
                    "border":     "#9B5DE5",
                    "highlight":  {"background": "#250A40", "border": "#C99BFF"},
                },
                size=16,
                shape="box",
                title=d_tip,
                font={"size": 10, "color": "#C99BFF", "face": "arial"},
                borderWidth=1,
                mass=0.8,
            )
            net.add_edge(
                b_name, nid,
                color={"color": "#9B5DE5", "opacity": 0.4},
                width=1,
                dashes=[4, 4],
            )

        # ── Key fact nodes ────────────────────────────────────────
        for k, fact in enumerate(branch.get("key_facts", [])[:2]):
            nid     = f"fact__{b_name}__{k}"
            f_short = fact if len(fact) <= 30 else fact[:29] + "..."
            f_tip   = (
                "<div style='font-family:arial;padding:10px;"
                "background:#1A1400;border-radius:8px;max-width:240px;"
                "border:1px solid #F9C74F;'>"
                "<b style='color:#FFE08A;font-size:11px;'>Key Fact</b>"
                "<p style='color:#FFF5CC;margin:5px 0 0;font-size:12px;'>" + fact + "</p>"
                "</div>"
            )
            net.add_node(
                nid,
                label="Fact: " + f_short,
                color={
                    "background": "#1A1400",
                    "border":     "#F9C74F",
                    "highlight":  {"background": "#3D2800", "border": "#FFE08A"},
                },
                size=15,
                shape="box",
                title=f_tip,
                font={"size": 10, "color": "#FFE08A", "face": "arial"},
                borderWidth=1,
                mass=0.8,
            )
            net.add_edge(
                b_name, nid,
                color={"color": "#F9C74F", "opacity": 0.35},
                width=1,
                dashes=[2, 6],
            )

    # ── Save + inject UI overlay ──────────────────────────────────
    tmp      = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
    tmp_path = tmp.name
    tmp.close()
    net.save_graph(tmp_path)
    with open(tmp_path, "r", encoding="utf-8") as f:
        html = f.read()
    os.unlink(tmp_path)

    overlay = """
<style>
body { margin:0; overflow:hidden; }
#mynetwork { border: none !important; }

#map-legend {
  position:fixed; bottom:20px; left:20px; z-index:9999;
  background:rgba(22,27,34,0.95);
  border:1px solid #30363D; border-radius:12px;
  padding:12px 16px; font-family:arial;
  font-size:11px; color:#8B949E;
  backdrop-filter:blur(10px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.5);
  min-width: 160px;
}
#map-legend .leg-title {
  color:#E6EDF3; font-weight:bold;
  font-size:12px; margin-bottom:8px;
  padding-bottom:6px; border-bottom:1px solid #30363D;
}
#map-legend .leg-row {
  display:flex; align-items:center;
  gap:8px; margin:4px 0;
}
#map-legend .dot {
  width:12px; height:12px; border-radius:3px;
  flex-shrink:0;
}

#map-controls {
  position:fixed; top:20px; right:20px; z-index:9999;
  background:rgba(22,27,34,0.95);
  border:1px solid #30363D; border-radius:12px;
  padding:12px 16px; font-family:arial;
  font-size:11px; color:#8B949E;
  backdrop-filter:blur(10px);
  box-shadow: 0 4px 20px rgba(0,0,0,0.5);
}
#map-controls .ctrl-title {
  color:#E6EDF3; font-weight:bold;
  font-size:12px; margin-bottom:6px;
}
#map-controls .ctrl-row { margin:3px 0; }

#map-topic {
  position:fixed; top:20px; left:50%; transform:translateX(-50%);
  z-index:9999;
  background:rgba(255,107,53,0.15);
  border:1px solid #FF6B35; border-radius:20px;
  padding:6px 20px; font-family:arial;
  font-size:13px; font-weight:bold; color:#FF6B35;
  backdrop-filter:blur(10px);
}
</style>

<div id="map-topic">Mind Map</div>

<div id="map-legend">
  <div class="leg-title">Node Types</div>
  <div class="leg-row"><div class="dot" style="background:#FF6B35;border-radius:50%;"></div> Central Topic</div>
  <div class="leg-row"><div class="dot" style="background:#4895EF;"></div> Main Branch</div>
  <div class="leg-row"><div class="dot" style="background:#161B22;border:1px solid #4895EF;border-radius:50%;"></div> Sub-Topic</div>
  <div class="leg-row"><div class="dot" style="background:#0A1E3D;border:1px solid #4895EF;"></div> Key Point</div>
  <div class="leg-row"><div class="dot" style="background:#1A0D30;border:1px solid #9B5DE5;"></div> Definition</div>
  <div class="leg-row"><div class="dot" style="background:#1A1400;border:1px solid #F9C74F;"></div> Key Fact</div>
</div>

<div id="map-controls">
  <div class="ctrl-title">Controls</div>
  <div class="ctrl-row">🖱️ Drag to reposition</div>
  <div class="ctrl-row">🔍 Scroll to zoom</div>
  <div class="ctrl-row">👆 Hover for details</div>
  <div class="ctrl-row">📌 Click to select</div>
</div>

<script>
// Update the title in the overlay once network is ready
window.addEventListener('load', function() {
  try {
    var nodes = network.body.data.nodes;
    var firstNode = nodes.get(nodes.getIds()[0]);
    if (firstNode) {
      document.getElementById('map-topic').innerText = firstNode.label || 'Mind Map';
    }
  } catch(e) {}
});
</script>
"""
    html = html.replace("</body>", overlay + "\n</body>")
    return html


# ══════════════════════════════════════════════════════════════════
#  STATIC MAP  — clean radial matplotlib layout
# ══════════════════════════════════════════════════════════════════
def generate_static_map(data: dict) -> plt.Figure:
    import math

    branches = data.get("branches", [])
    central  = data.get("central_topic", "Mind Map")
    summary  = data.get("summary", "")
    n        = len(branches)

    fig = plt.figure(figsize=(26, 20))
    ax  = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.axis("off")

    W, H = 26, 20
    cx, cy = W / 2, H / 2

    # ── Title ─────────────────────────────────────────────────────
    ax.text(cx, H - 0.6, central,
            ha="center", va="top",
            fontsize=24, fontweight="bold",
            color=TEXT, fontfamily="DejaVu Sans")
    if summary:
        ax.text(cx, H - 1.4, summary,
                ha="center", va="top",
                fontsize=10, color=MUTED,
                style="italic", fontfamily="DejaVu Sans",
                wrap=True)

    # ── Central node ──────────────────────────────────────────────
    _static_node(ax, cx, cy, central,
                 bg=CENTER, border="#FFAA80",
                 w=2.4, h=0.9,
                 fontsize=14, bold=True, fc=TEXT)

    # Radial positions for branches
    r_branch = 6.5
    angles   = [2 * math.pi * i / n - math.pi / 2 for i in range(n)]

    for idx, (branch, angle) in enumerate(zip(branches, angles)):
        b_name = branch.get("name", "")
        b_col  = branch.get("color", "blue")
        b_imp  = int(branch.get("importance", 2))
        c      = _c(b_col)

        bx = cx + r_branch * math.cos(angle)
        by = cy + r_branch * math.sin(angle)

        # ── Edge: center → branch ─────────────────────────────────
        ax.plot([cx, bx], [cy, by],
                color=c["node"],
                linewidth=3.5 if b_imp == 3 else 2.2,
                alpha=0.75, zorder=1,
                solid_capstyle="round")

        # ── Branch node ───────────────────────────────────────────
        bw = 2.0 if b_imp == 3 else 1.7
        bh = 0.72 if b_imp == 3 else 0.60
        _static_node(ax, bx, by, b_name,
                     bg=c["node"], border=c["light"],
                     w=bw, h=bh,
                     fontsize=11 if b_imp == 3 else 9,
                     bold=True, fc="#FFFFFF")

        # ── Key points around branch ──────────────────────────────
        kps       = branch.get("key_points", [])[:4]
        r_kp      = 2.8
        spread    = math.pi * 0.60
        base_ang  = angle
        kp_angles = [
            base_ang + spread * (i - (len(kps) - 1) / 2.0) / max(len(kps) - 1, 1)
            for i in range(len(kps))
        ] if len(kps) > 1 else [base_ang]

        for kp, ka in zip(kps, kp_angles):
            kx = bx + r_kp * math.cos(ka)
            ky = by + r_kp * math.sin(ka)
            kx = max(0.8, min(W - 0.8, kx))
            ky = max(0.8, min(H - 0.8, ky))

            ax.plot([bx, kx], [by, ky],
                    color=c["node"],
                    linewidth=1.3, alpha=0.45, zorder=1,
                    linestyle="--", dash_capstyle="round")
            _static_node(ax, kx, ky, kp,
                         bg=c["dark"], border=c["node"],
                         w=1.55, h=0.46,
                         fontsize=7.5, bold=False,
                         fc=c["text"])

        # ── Sub-branches ──────────────────────────────────────────
        subs      = branch.get("sub_branches", [])[:2]
        r_sb      = 2.2
        sb_spread = math.pi * 0.28
        sb_angles = [
            angle + math.pi * 0.18 + sb_spread * (i - (len(subs) - 1) / 2.0) / max(len(subs) - 1, 1)
            for i in range(len(subs))
        ] if subs else []

        for sb, sa in zip(subs, sb_angles):
            sx = bx + r_sb * math.cos(sa)
            sy = by + r_sb * math.sin(sa)
            sx = max(0.8, min(W - 0.8, sx))
            sy = max(0.8, min(H - 0.8, sy))
            sb_name = sb.get("name", "")
            ax.plot([bx, sx], [by, sy],
                    color=c["node"],
                    linewidth=1.6, alpha=0.55, zorder=1,
                    linestyle=(0, (5, 2)))
            _static_node(ax, sx, sy, sb_name,
                         bg=SURFACE, border=c["node"],
                         w=1.45, h=0.44,
                         fontsize=8, bold=True,
                         fc=c["light"])

    # ── Legend ────────────────────────────────────────────────────
    legend_items = [
        mpatches.Patch(color=CENTER,    label="Central Topic"),
        mpatches.Patch(color="#E63946", label="Red Branch"),
        mpatches.Patch(color="#4895EF", label="Blue Branch"),
        mpatches.Patch(color="#2DC653", label="Green Branch"),
        mpatches.Patch(color="#9B5DE5", label="Purple Branch"),
        mpatches.Patch(color="#00B4D8", label="Teal Branch"),
        mpatches.Patch(color="#F72585", label="Pink Branch"),
        mpatches.Patch(color="#F9C74F", label="Yellow Branch"),
        mpatches.Patch(color=SURFACE,   label="Sub-Topic"),
    ]
    leg = ax.legend(
        handles=legend_items,
        loc="lower right",
        facecolor=SURFACE,
        edgecolor=BORDER,
        labelcolor=TEXT,
        fontsize=8.5,
        framealpha=0.95,
        ncol=2,
        bbox_to_anchor=(0.99, 0.01),
    )

    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    return fig


# ══════════════════════════════════════════════════════════════════
#  STATIC HELPER — draw a clean rounded-rect node
# ══════════════════════════════════════════════════════════════════
def _static_node(ax, x, y, label, bg, border, w, h,
                 fontsize=10, bold=False, fc=TEXT):
    from matplotlib.patches import FancyBboxPatch

    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.06",
        facecolor=bg, edgecolor=border,
        linewidth=1.5, zorder=3, alpha=0.97,
    )
    ax.add_patch(box)

    wrapped = _wrap(label, max(10, int(w * 11)))
    ax.text(
        x, y, wrapped,
        ha="center", va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color=fc, zorder=4,
        multialignment="center",
        fontfamily="DejaVu Sans",
    )


# ══════════════════════════════════════════════════════════════════
#  TOOLTIP BUILDERS
# ══════════════════════════════════════════════════════════════════
def _tip_center(central, summary, total) -> str:
    t = str(total) if total else ""
    return (
        "<div style='font-family:arial;padding:14px;"
        "background:" + SURFACE + ";border-radius:12px;max-width:280px;"
        "border:2px solid #FF6B35;'>"
        "<b style='color:#FF6B35;font-size:16px;'>" + central + "</b>"
        "<p style='color:#E6EDF3;margin:8px 0 0;font-size:12px;'>" + summary + "</p>"
        + ("<p style='color:#8B949E;margin:6px 0 0;font-size:11px;'>Concepts extracted: " + t + "</p>" if t else "") +
        "</div>"
    )


def _tip_branch(branch, c, emoji) -> str:
    b_name = branch.get("name", "")
    b_imp  = branch.get("importance", 2)
    stars  = "★" * int(b_imp) + "☆" * (3 - int(b_imp))

    kp_html = "".join(
        "<li style='margin:3px 0;color:" + c["text"] + ";font-size:11px;'>" + kp + "</li>"
        for kp in branch.get("key_points", [])
    )
    fact_html = "".join(
        "<li style='margin:3px 0;color:#FFE08A;font-size:11px;'>Fact: " + f + "</li>"
        for f in branch.get("key_facts", [])
    )
    def_html = "".join(
        "<li style='margin:3px 0;font-size:11px;'>"
        "<span style='color:" + c["light"] + ";font-weight:bold;'>" + t + ":</span> "
        "<span style='color:#8B949E;'>" + d + "</span></li>"
        for t, d in branch.get("definitions", {}).items()
    )

    html = (
        "<div style='font-family:arial;padding:14px;"
        "background:" + SURFACE + ";border-radius:12px;max-width:280px;"
        "border:1px solid " + c["node"] + ";'>"
        "<div style='display:flex;justify-content:space-between;align-items:center;"
        "margin-bottom:8px;padding-bottom:8px;border-bottom:1px solid #30363D;'>"
        "<b style='color:" + c["light"] + ";font-size:14px;'>" + emoji + " " + b_name + "</b>"
        "<span style='color:" + c["node"] + ";font-size:13px;'>" + stars + "</span>"
        "</div>"
    )
    if kp_html:
        html += "<b style='color:#8B949E;font-size:10px;text-transform:uppercase;letter-spacing:.06em;'>KEY POINTS</b><ul style='padding-left:16px;margin:4px 0 8px;'>" + kp_html + "</ul>"
    if fact_html:
        html += "<b style='color:#8B949E;font-size:10px;text-transform:uppercase;letter-spacing:.06em;'>KEY FACTS</b><ul style='padding-left:16px;margin:4px 0 8px;'>" + fact_html + "</ul>"
    if def_html:
        html += "<b style='color:#8B949E;font-size:10px;text-transform:uppercase;letter-spacing:.06em;'>DEFINITIONS</b><ul style='padding-left:16px;margin:4px 0;'>" + def_html + "</ul>"
    html += "</div>"
    return html


def _tip_simple(text, color) -> str:
    return (
        "<div style='font-family:arial;padding:8px 12px;"
        "background:" + SURFACE + ";border-radius:8px;max-width:240px;"
        "border:1px solid " + color + ";color:#E6EDF3;font-size:12px;line-height:1.5;'>"
        + text + "</div>"
    )


# ══════════════════════════════════════════════════════════════════
#  UTILITY
# ══════════════════════════════════════════════════════════════════
def _wrap(text: str, width: int) -> str:
    words, lines, cur, count = text.split(), [], [], 0
    for w in words:
        if count + len(w) + len(cur) <= width:
            cur.append(w); count += len(w)
        else:
            if cur: lines.append(" ".join(cur))
            cur, count = [w], len(w)
    if cur: lines.append(" ".join(cur))
    return "\n".join(lines[:3])


def _truncate(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n - 1] + "..."