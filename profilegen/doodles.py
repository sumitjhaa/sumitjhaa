"""Animated mascots drawn in a 200 x 180 box: draw(c, paper) -> markup, where c is the theme's red (outline and
accents) and paper the page colour. Motion eases in and out."""

EASE = ".45 0 .55 1"
CREAM, SHADE, DARK = "#F3E2C4", "#E2C69C", "#2B1714"  # fur, fur in shadow, eyes and nose: same in both themes


def _keys(values):
    n = len(values.split(";")) - 1
    return (f'calcMode="spline" keyTimes="{";".join(f"{k / n:g}" for k in range(n + 1))}" '
            f'keySplines="{";".join([EASE] * n)}"')


def move(kind, values, dur, begin=0):
    """Eased, endlessly repeating transform; additive, so several stack on one group."""
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite" additive="sum" {_keys(values)}/>')


def loaf_dog(c, paper):
    """A cream dog lying flat like a loaf of bread: breathes, wags and blinks."""
    ink = f'stroke="{c}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"'
    body = ("M26,154 C15,154 12,148 12,138 L12,98 C12,88 17,83 25,83 C24,66 37,56 51,63 C57,66 61,71 63,77 "
            "C70,67 87,65 96,75 C100,80 101,86 99,91 C130,88 160,104 180,132 C190,146 185,155 172,155 Z")
    shade = "M100,130 C124,124 156,128 178,140 C184,150 180,155 172,155 L102,155 Z"  # belly side in shadow
    tail = ("M150,108 C147,88 151,71 160,60 C169,73 170,93 163,112 Z")
    blink = ('<animate attributeName="ry" values="{r};{r};0.6;{r}" keyTimes="0;0.9;0.95;1" dur="4.6s" '
             'repeatCount="indefinite"/>')
    face = (f'<ellipse cx="42" cy="104" rx="3.6" ry="4.2" fill="{DARK}">{blink.format(r=4.2)}</ellipse>'
            f'<ellipse cx="70" cy="104" rx="3.6" ry="4.2" fill="{DARK}">{blink.format(r=4.2)}</ellipse>'
            f'<ellipse cx="32" cy="120" rx="8" ry="5" fill="{c}" opacity="0.35"/>'
            f'<ellipse cx="82" cy="120" rx="8" ry="5" fill="{c}" opacity="0.35"/>'
            f'<ellipse cx="56" cy="123" rx="11.5" ry="8.5" fill="{DARK}"/>'
            f'<ellipse cx="52" cy="120" rx="3.4" ry="2.4" fill="#FFFFFF" opacity="0.85"/>'
            f'<path d="M56,131 v5 M49,138 q7,5 14,0" fill="none" stroke="{DARK}" stroke-width="2.6" stroke-linecap="round"/>')
    ears = (f'<path d="M30,84 C30,72 44,68 49,77 C44,76 38,80 37,87 Z" fill="{c}" opacity="0.55"/>'
            f'<path d="M70,82 C74,71 88,71 91,81 C86,78 79,80 77,87 Z" fill="{c}" opacity="0.55"/>')
    lines = (f'<path d="M92,114 C98,128 100,141 98,155 M122,106 C146,112 164,126 170,142 '
             f'M24,155 v-10 M40,155 v-10" fill="none" {ink}/>')
    breathe = ('<animateTransform attributeName="transform" type="scale" values="1 1;1.012 1.03;1 1" dur="2.6s" '
               f'repeatCount="indefinite" {_keys("1 1;1.012 1.03;1 1")}/>')
    return (f'<ellipse cx="98" cy="160" rx="88" ry="7" fill="{c}" opacity="0.18"/>'
            f'<g><path d="{tail}" fill="{CREAM}" {ink}/>{move("rotate", "-16 157 110;16 157 110;-16 157 110", 0.7)}</g>'
            f'<g transform="translate(98 155)"><g>{breathe}<g transform="translate(-98 -155)">'
            f'<path d="{body}" fill="{CREAM}"/><path d="{shade}" fill="{SHADE}"/>'
            f'<path d="{body}" fill="none" {ink}/>{ears}{lines}{face}</g></g></g>')

