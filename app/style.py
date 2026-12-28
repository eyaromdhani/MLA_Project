"""Colors, CSS and small HTML blocks. Pink = breast cancer awareness, teal = benign, raspberry = malignant."""
from urllib.parse import quote

import streamlit as st

BENIGN, MALIGNANT, INK, MUTED = "#2FA58F", "#B81D5B", "#2E1526", "#7A5B6B"
ROSE, LILAC, MINT, APRICOT = "#F6C3D5", "#DAD0F2", "#BDE3D9", "#FBD8A6"
GROUP_COLOR = {"low": MINT, "medium": APRICOT, "high": ROSE}
GROUP_ICON = {"low": "●", "medium": "▲", "high": "◆"}

CSS = """
<style>
.block-container {padding-top: 3.2rem; max-width: 1280px;}
h1, h2, h3 {letter-spacing: -0.02em;}
[data-testid="stSidebar"] {border-radius: 0 28px 28px 0;}
[data-testid="stSidebarNav"] a {border-radius: 14px; padding: .45rem .7rem;}
[data-testid="stSidebarNav"] a[aria-current="page"] {background: #F6C3D5;}
[data-testid="stSidebarNav"] a[aria-current="page"] * {color: #33132A !important; font-weight: 600;}
.card {position: relative; overflow: hidden; border-radius: 22px; padding: 20px 22px; color: #2E1526;
       margin-bottom: 4px; min-height: 176px;}
.card h4 {margin: 0 0 12px 0; padding: 0; font-size: 1.1rem; font-weight: 600; color: #2E1526;}
.card .stats {display: flex; gap: 24px; flex-wrap: wrap; position: relative; z-index: 1;}
.card .stats b {display: block; font-size: 1.45rem; line-height: 1.2;}
.card .stats span {font-size: .78rem; color: #5A3B4C;}
.card .shape {position: absolute; right: -16px; top: -16px; opacity: .55; background-size: contain; background-repeat: no-repeat;}
.card p {position: relative; z-index: 1; margin: 12px 0 0 0; font-size: .87rem; color: #4A2C3D; max-width: 82%;}
.strip {display: flex; gap: 3px; margin-top: 16px; position: relative; z-index: 1;}
.strip div {height: 14px; border-radius: 4px; min-width: 4px;}
.gauge {position: relative; height: 18px; border-radius: 9px; margin: 30px 0 28px 0; display: flex; gap: 2px;}
.gauge .zone {height: 18px;}
.gauge .needle {position: absolute; top: -8px; width: 4px; height: 34px; border-radius: 2px; background: #2E1526;}
.gauge .mark {position: absolute; top: 24px; transform: translateX(-50%); font-size: .74rem; color: #5A3B4C; white-space: nowrap;}
.pill {display: inline-block; border-radius: 999px; padding: 4px 14px; font-size: .85rem; font-weight: 600; color: #2E1526;}
.steps {display: flex; gap: 10px; flex-wrap: wrap;}
.steps div {flex: 1; min-width: 140px; background: #fff; border: 1px solid #EBD5D8; border-radius: 18px; padding: 14px 16px;}
.steps b {display: block; color: #2E1526;} .steps span {font-size: .82rem; color: #7A5B6B;}
.note {font-size: .82rem; color: #7A5B6B;}
</style>
"""

def shape_css(name, body, size=120):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 140">{body}</svg>'
    return f'.shape-{name} {{background-image: url("data:image/svg+xml,{quote(svg)}"); width: {size}px; height: {size}px;}}'


# Shapes in the corner of the cards: pink ribbon, cell with its nucleus, medical cross, drop
SHAPES = "\n".join([
    shape_css("ribbon", '<path d="M70 14c-20 0-24 22-13 40l42 72M70 14c20 0 24 22 13 40l-42 72" fill="none" '
                        'stroke="#E88DB0" stroke-width="17" stroke-linecap="round"/>', 140),
    shape_css("cell", '<circle cx="74" cy="64" r="56" fill="#86CBBB"/><circle cx="64" cy="70" r="21" fill="#E3F4F0"/>'),
    shape_css("cross", '<path d="M52 12h36v40h40v36H88v40H52V88H12V52h40z" fill="#EDB765"/>'),
    shape_css("drop", '<path d="M70 10c28 38 44 56 44 78a44 44 0 0 1-88 0c0-22 16-40 44-78z" fill="#B3A3E3"/>'),
])


def apply():
    st.html(CSS + f"<style>{SHAPES}</style>")


def card(title, stats, color, shape, text="", extra=""):
    blocks = "".join(f"<div><b>{value}</b><span>{label}</span></div>" for value, label in stats)
    st.html(f'<div class="card" style="background:{color}"><div class="shape shape-{shape}"></div><h4>{title}</h4>'
            f'<div class="stats">{blocks}</div>{extra}{f"<p>{text}</p>" if text else ""}</div>')


def group_strip(counts):
    total = max(sum(counts.values()), 1)
    colors = {"low": BENIGN, "medium": "#E09A1A", "high": MALIGNANT}
    return '<div class="strip">' + "".join(
        f'<div title="{g}: {n}" style="background:{colors[g]};width:{100 * n / total:.1f}%"></div>'
        for g, n in counts.items() if n) + "</div>"


def gauge(risk, threshold):
    st.html(f"""<div class="gauge">
      <div class="zone" style="width:10%;background:{MINT};border-radius:9px 0 0 9px"></div>
      <div class="zone" style="width:40%;background:{APRICOT}"></div>
      <div class="zone" style="width:50%;background:{ROSE};border-radius:0 9px 9px 0"></div>
      <div class="needle" style="left:calc({risk * 100:.1f}% - 2px)"></div>
      <div class="mark" style="left:4%">low</div><div class="mark" style="left:42%">medium</div>
      <div class="mark" style="left:75%">high</div>
      <div class="mark" style="left:{threshold * 100:.0f}%;top:-22px">▼ alert from {threshold:.0%}</div></div>""")


def pill(group):
    return f'<span class="pill" style="background:{GROUP_COLOR[group]}">{GROUP_ICON[group]} {group} risk</span>'
