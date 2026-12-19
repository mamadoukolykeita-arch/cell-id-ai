"""Graphiques SVG générés côté serveur (aucun script externe, compatible CSP stricte)."""
import base64
from xml.sax.saxutils import escape
from . import ml

COLORS = ["#2dd4bf", "#c084fc", "#38bdf8", "#fb7185"]
BG = "#0b1526"
GRID = "#23364f"
TEXT = "#c9d8ec"


def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _title(text, x, y, size=13, anchor="start", color=TEXT, weight="600"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-family="Helvetica,Arial,sans-serif" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(text)}</text>')


def roc_svg(series):
    if not series:
        return None
    w, h, left, right, top, bottom = 540, 380, 55, 22, 34, 48
    pw, ph = w - left - right, h - top - bottom
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
           _title("Courbes ROC — un contre tous", left, 22, 14)]
    for i in range(5):
        v = i / 4
        x, y = left + v * pw, top + (1 - v) * ph
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+pw}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top+ph}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_title(f"{v:.2f}", x, top + ph + 18, 10, "middle", "#7f93ad", "400"))
        out.append(_title(f"{v:.2f}", left - 8, y + 3, 10, "end", "#7f93ad", "400"))
    out.append(f'<line x1="{left}" y1="{top+ph}" x2="{left+pw}" y2="{top}" stroke="#64748b" stroke-width="1" stroke-dasharray="5 5"/>')
    out.append(_title("Taux de faux positifs", left + pw / 2, h - 8, 11, "middle"))
    out.append(f'<text transform="translate(14,{top+ph/2}) rotate(-90)" fill="{TEXT}" font-size="11" '
               'font-family="Helvetica,Arial,sans-serif" text-anchor="middle">Taux de vrais positifs</text>')
    for i, s in enumerate(series):
        c = COLORS[i % len(COLORS)]
        pts = " ".join(f"{left + f * pw:.1f},{top + (1 - t) * ph:.1f}" for f, t in zip(s["fpr"], s["tpr"]))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>')
        out.append(_title(f"{s['class']} (AUC {s['auc']:.3f})", left + 6, top + 18 + i * 17, 11, "start", c))
    out.append("</svg>")
    return _uri("".join(out))


def bars_svg(bars):
    if not bars:
        return None
    w, h, left, right, top, bottom = 540, 300, 48, 20, 34, 55
    pw, ph = w - left - right, h - top - bottom
    keys = [("accuracy", "Accuracy"), ("precision", "Précision"), ("recall", "Rappel"), ("f1", "F1")]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
           _title("Métriques des modèles (jeu de test indépendant)", left, 22, 14)]
    for i in range(5):
        v = i / 4
        y = top + (1 - v) * ph
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left+pw}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_title(f"{int(v*100)}", left - 8, y + 3, 10, "end", "#7f93ad", "400"))
    group_w = pw / len(keys)
    bar_w = min(26, group_w / 3.2)
    for gi, (key, label) in enumerate(keys):
        gx = left + gi * group_w
        for bi, item in enumerate(bars):
            val = max(0.0, min(1.0, float(item.get(key, 0))))
            bh = val * ph
            bx = gx + group_w / 2 - bar_w + bi * (bar_w + 4)
            color = COLORS[bi % len(COLORS)]
            out.append(f'<rect x="{bx:.1f}" y="{top + ph - bh:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{color}" opacity="0.85"/>')
            out.append(_title(f"{val*100:.0f}", bx + bar_w / 2, top + ph - bh - 4, 9, "middle", color))
        out.append(_title(label, gx + group_w / 2, top + ph + 18, 11, "middle"))
    for bi, item in enumerate(bars):
        out.append(f'<rect x="{left + bi * 130}" y="{h - 14}" width="10" height="10" rx="2" fill="{COLORS[bi % len(COLORS)]}"/>')
        out.append(_title(item["name"], left + bi * 130 + 15, h - 5, 10))
    out.append("</svg>")
    return _uri("".join(out))


def confusion_svg(cm):
    if not cm or not cm.get("matrix"):
        return None
    labels, matrix = cm["labels"], cm["matrix"]
    n = len(labels)
    cell, left, top = 54, 78, 46
    w, h = left + n * cell + 20, top + n * cell + 46
    flat = [v for row in matrix for v in row]
    mx = max(flat) or 1
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="{BG}" rx="12"/>',
           _title("Matrice de confusion — forêt aléatoire", left - 28, 22, 13)]
    for j, lab in enumerate(labels):
        out.append(_title(lab, left + j * cell + cell / 2, top - 10, 10, "middle", "#7dd3fc"))
    for i, lab in enumerate(labels):
        out.append(_title(lab, left - 8, top + i * cell + cell / 2 + 3, 10, "end", "#7dd3fc"))
        for j, v in enumerate(matrix[i]):
            ratio = v / mx
            r, g, b = 12 + int(30 * ratio), 40 + int(170 * ratio), 70 + int(120 * ratio)
            x, y = left + j * cell, top + i * cell
            out.append(f'<rect x="{x}" y="{y}" width="{cell-3}" height="{cell-3}" rx="4" fill="rgb({r},{g},{b})"/>')
            out.append(_title(str(v), x + (cell - 3) / 2, y + (cell - 3) / 2 + 4, 12, "middle", "#ffffff"))
    out.append(_title("Réel (lignes) · Prédit (colonnes)", left - 28, h - 12, 10, "start", "#7f93ad", "400"))
    out.append("</svg>")
    return _uri("".join(out))


def visualization_data():
    data = ml.visualization_data()
    return {"roc": roc_svg(data["roc"]), "bars": bars_svg(data["bars"]),
            "confusion": confusion_svg(data["confusion"]), "auc": {r["class"]: r["auc"] for r in data["roc"]}}
