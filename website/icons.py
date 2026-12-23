"""Inline navigation icons, all on a 24-unit grid."""

SHAPES = {
    "search": "M21 21l-5-5 M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0",
    "arrow": "M4 12h16m-7-7 7 7-7 7",
    "left": "M20 12H4m7 7-7-7 7-7",
    "down": "m6 9 6 6 6-6",
    "next": "m9 5 7 7-7 7",
    "clock": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2",
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "book": "M12 6q-4-3-10-2v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15",
    "layers": "M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5",
    "play": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M10 8.5v7l5.5-3.5Z",
    "pen": "M15 6l3 3M5 16 17 4q1.5-1.5 3 0t0 3L8 19l-5 1z",
    "chart": "M4 3v17h17M9 15v-4m5 4V6m5 9v-3",
    "award": "M19 9a7 7 0 1 1-14 0 7 7 0 1 1 14 0M8 15l-1 7 5-3 5 3-1-7",
    "scope": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0",
    "cpu": "M5 5h14v14H5zm4 4h6v6H9zM9 2v3m6-3v3m7 4h-3m3 6h-3M9 22v-3m6 3v-3M2 9h3m-3 6h3",
    "menu": "M3 5h18M3 12h18M3 19h18",
    "x": "m5 5 14 14M19 5 5 19",
    "moon": "M21 14A9.5 9.5 0 1 1 10 3a8 8 0 0 0 11 11Z",
    "sun": "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4",
    "check": "m4 13 5 5L20 6",
    "external": "M14 3h7v7M11 13l10-10M9 5H4v15h15v-5",
    "github": "M9 22v-3c-4 1.2-4-2-6-2.5m12 5.5v-4a3.5 3.5 0 0 0-1-2.4c3.3-.4 6-1.4 6-6A4.7 4.7 0 0 0 18.6 6c.3-1 .4-2.4-.1-3.6 0 0-1-.2-3.6 1.4a14 14 0 0 0-6 0C6.3 2.2 5.3 2.4 5.3 2.4 4.8 3.6 5 5 5.3 6A4.7 4.7 0 0 0 4 9.6c0 4.6 2.7 5.6 6 6A3.5 3.5 0 0 0 9 18",
}


def icon(name):
    return (
        f'<svg aria-hidden="true" class="ico i-{name}" viewBox="0 0 24 24" width="20" height="20" '
        f'fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" '
        f'stroke-linejoin="round"><path d="{SHAPES[name]}"/></svg>'
    )
