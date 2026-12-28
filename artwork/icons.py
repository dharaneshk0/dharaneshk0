"""Rebuild the self-contained animated project illustrations."""

from pathlib import Path

import random

assets = Path(__file__).resolve().parents[1] / "assets"
assets.mkdir(exist_ok=True)


def image(slug, title, colors, css, draw):
    dark, mid, light, glint = colors
    r = random.Random(42)
    stars = "".join(
        f'<circle cx="{r.randrange(6, 355)}" cy="{r.randrange(6, 212)}" r="{r.choice([0.7, 1, 1.45])}" opacity="{r.choice([0.3, 0.42, 0.55, 0.85])}"/>'
        for _ in range(53)
    )
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 224" width="360" height="224" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
  <radialGradient id="night" r=".76" cx=".54" cy=".88"><stop stop-color="{mid}"/><stop offset="1" stop-color="{dark}"/></radialGradient>
  <linearGradient id="glass" x2="1" y2="1"><stop stop-color="{light}"/><stop offset=".46" stop-color="{mid}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
  <linearGradient id="steel" x2=".25" y2="1"><stop stop-color="#fffcf5"/><stop offset=".51" stop-color="{glint}"/><stop offset="1" stop-color="{light}"/></linearGradient>
  <linearGradient id="ink" x2=".8" y2="1"><stop stop-color="{dark}"/><stop offset="1" stop-color="#0c162e"/></linearGradient>
  <path id="star" d="M0-10Q1-1 8 0Q1 1 0 10Q-1 1-8 0Q-1-1 0-10"/>
  <filter id="bloom" x="-90%" y="-90%" width="280%" height="280%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<style>
  @keyframes hover {{ 50% {{ transform:translateY(-5px) }} }}
  @keyframes sparkle {{ 50% {{ opacity:.28 }} }}
  .scene {{ animation:hover 4.8s ease-in-out infinite }}
  .glint {{ animation:sparkle 3.6s ease-in-out infinite }}
  {css}
  @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="360" height="224" rx="18" fill="url(#night)"/>
<g fill="{glint}">{stars}<g class="glint"><use href="#star" x="60" y="54"/><use href="#star" x="303" y="155"/><use href="#star" transform="translate(313 79) scale(.6)"/><use href="#star" transform="translate(37 144) scale(.5)"/></g></g>
<g fill="none" stroke="{light}" opacity=".35"><ellipse cx="180" cy="188" rx="95" ry="11"/><ellipse cx="180" cy="188" rx="120" ry="17" stroke-dasharray="2 7"/></g>
<g class="scene">{draw}</g></svg>'''
    (assets / (slug + ".svg")).write_text(content, encoding="utf-8")


bars = "".join(
    f'<path class="bar" style="animation-delay:-{(i * 157) % 920}ms" d="M{134 + 6 * i} {96 - k}v{2 * k}"/>'
    for i, k in enumerate([2, 5, 10, 6, 14, 23, 13, 6, 9, 18, 11, 6, 12, 5, 2])
)
image(
    "proxie",
    "Proxie voice interface",
    ("#101837", "#1f6286", "#49aeb7", "#9bf8eb"),
    """
  .bar { transform-origin:0 96px; animation:pulse .92s ease-in-out infinite }
  @keyframes pulse { 45% { transform:scaleY(.37) } 78% { transform:scaleY(1.06) } }
  .echo { animation:sparkle 1.8s ease-in-out infinite }
""",
    """
<g fill="none" stroke="#9bf8eb" stroke-width="4" stroke-linecap="round">
 <path class="echo" d="M78 95q-14 17 0 34m199-34q14 17 0 34"/>
 <path class="echo" style="animation-delay:-.45s" opacity=".6" d="M64 85q-21 27 0 54m227-54q21 27 0 54"/>
</g>
<rect x="130" y="155" width="18" height="26" fill="#101a32" rx="6"/><rect x="209" y="155" width="18" height="26" fill="#101a32" rx="6"/>
<path d="M231 68l25-42" stroke="#a5d5e9" stroke-width="5"/><circle cx="256" cy="26" r="7" fill="#ff995d"/>
<path d="M142 71v-9q0-20 20-20h30q20 0 20 20v9" stroke="#97e4e4" stroke-width="8" fill="none"/>
<rect x="106" y="61" width="160" height="112" rx="26" fill="url(#glass)" stroke="#7dd8dd" stroke-width="2"/>
<rect x="95" y="61" width="160" height="112" rx="26" fill="url(#steel)"/>
<rect x="106" y="72" width="137" height="55" rx="18" fill="url(#ink)" stroke="#2f7398" stroke-width="3"/>
<g transform="translate(0 3)" stroke="#6bffeb" stroke-linecap="round" stroke-width="3.8">"""
    + bars
    + """</g>
<rect x="114" y="140" width="70" height="17" rx="8" fill="#2a6480"/>
<path d="M123 144v9m9-9v9m9-9v9m9-9v9m9-9v9m9-9v9m9-9v9" stroke="#142545" stroke-width="4" stroke-linecap="round"/>
<circle cx="221" cy="149" r="16" fill="#25465e"/><circle cx="219" cy="147" r="13" fill="#ff9362"/><path d="M220 145l5-6" stroke="#fff1cd" stroke-linecap="round" stroke-width="3"/>
""",
)
disks = ""
for j, y in enumerate([128, 92, 56]):
    disks += f"""
<g transform="translate(180 {y})"><g class="disk" style="animation-delay:-{j * 0.37}s">
<path d="M-88-3v19q0 5 8 9l64 28q16 7 32 0l64-28q8-4 8-9V-3" fill="url(#glass)" stroke="#99b3ff" stroke-width="1.8"/>
<path d="M0 36v19q8 2 16-2l64-28q8-4 8-9V-3" fill="#161d4b" opacity=".88"/>
<path d="M-80-9l66-27q14-5 28 0L80-9q17 7 0 15L14 34q-14 6-28 0L-80 6Q-97-2-80-9" fill="url(#steel)" stroke="#c4e9ff" stroke-width="1.8"/>
<path d="M-68 23l28 12" stroke="#183364" stroke-width="5.5" stroke-linecap="round"/>
<circle cx="50" cy="28" r="3.7" fill="#65ffe6" class="led"/><circle cx="63" cy="22.5" r="3.7" fill="#ffb06e"/>
{'''<ellipse rx="43" ry="18.6" fill="#172850"/><ellipse rx="31" ry="13.5" fill="none" stroke="#40ded6" stroke-width="6"/><path d="M0-13.5A31 13.5 0 0 1 30.8 1" stroke="#ff9566" stroke-width="6" fill="none"/><ellipse rx="9" ry="4.6" fill="#ddeeff"/>''' if j == 2 else ""}
</g></g>"""
image(
    "storage",
    "Storage Reviewer disk analyzer",
    ("#111a35", "#324a97", "#567ddb", "#a5cfff"),
    """
  @keyframes stack {0%,18%,100%{transform:translateY(0)}55%{transform:translateY(-9px)}}
  .disk{animation:stack 3.7s ease-in-out infinite}
  .led{animation:sparkle 1.7s ease-in-out infinite}
""",
    disks,
)
image(
    "sdlc",
    "SmartSDLC developer tools",
    ("#181532", "#653c90", "#aa84e6", "#eec9ff"),
    """
  @keyframes type {0%,100%{stroke-dashoffset:0}40%{stroke-dashoffset:60}70%{stroke-dashoffset:0}}
  .typing{stroke-dasharray:60;animation:type 4.4s ease-in-out infinite}
  @keyframes check {0%,35%{stroke-dashoffset:0}56%{stroke-dashoffset:48}78%,100%{stroke-dashoffset:0}}
  .done{stroke-dasharray:48;animation:check 4.4s ease-in-out infinite}
""",
    """
<g transform="translate(22 -7) rotate(-7 180 112)"><rect x="83" y="48" width="172" height="116" rx="16" fill="url(#glass)" stroke="#d899ff" stroke-width="2"/></g>
<rect x="81" y="57" width="182" height="121" rx="16" fill="#7e66bc"/>
<rect x="77" y="53" width="182" height="121" rx="16" fill="url(#steel)"/>
<path d="M82 80h172v77q0 12-13 12H95q-13 0-13-12Z" fill="url(#ink)"/>
<circle cx="95" cy="67" r="4" fill="#eb6e62"/><circle cx="109" cy="67" r="4" fill="#edac54"/><circle cx="123" cy="67" r="4" fill="#32aeae"/>
<g stroke-linecap="round" stroke-width="5" fill="none"><path stroke="#8c81cc" d="M99 97h7m-7 15h7m-7 15h7m-7 15h7m-7 15h7"/>
<path stroke="#d4a6ff" d="M120 97h48m-34 15h21m-20 30h25m-40 15h32"/><path stroke="#ffb78e" d="M180 97h23m-55 30h24"/>
<path stroke="#69ead9" class="typing" d="M166 112h57"/><path stroke="#82baff" class="typing" style="animation-delay:-.6s" d="M181 127h29"/>
</g><circle cx="251" cy="151" r="36" fill="#164d59" stroke="#66cbd2" stroke-width="2"/><circle cx="250" cy="148" r="34" fill="#75f5d4"/>
<path class="done" d="M234 148l11 11 21-23" fill="none" stroke="#18354d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
""",
)
image(
    "hdi",
    "Human Development Index prediction",
    ("#0c1f33", "#276973", "#4cb6a6", "#a0f5d8"),
    """
  .turn{animation:rotate 14s linear infinite;transform-origin:180px 106px}
  @keyframes rotate{to{transform:rotate(360deg)}}
  .globe{animation:sparkle 5s ease-in-out infinite}
""",
    """
<circle cx="180" cy="106" r="75" fill="#60f7e4" opacity=".28" filter="url(#bloom)"/>
<circle cx="180" cy="106" r="74" fill="url(#glass)" stroke="#bcffdf" stroke-width="3"/>
<g stroke="#9ffce2" stroke-width="1.7" fill="none" opacity=".72" transform="rotate(21 180 106)">
<ellipse cx="180" cy="106" rx="34" ry="74"/><ellipse cx="180" cy="106" rx="59" ry="74"/>
<path d="M106 106h148m-148 0M115 72q65-9 130 0m-130 68q65 9 130 0M135 48q45-13 90 0m-90 116q45 13 90 0M180 32v148"/></g>
<g transform="rotate(-15 180 106)"><path d="M112 82C38 89 36 141 180 141S321 89 248 82" fill="none" stroke="#80d0c3" stroke-width="2" stroke-dasharray="5 6"/>
<path d="M77 119q77 49 207-1" fill="none" stroke="#e6fff7" stroke-width="2.5"/></g>
<g class="turn"><circle cx="180" cy="32" r="5.7" fill="#ffd398"/><circle cx="180" cy="180" r="5" fill="#a0f5d8"/></g>
<path d="M93 157l43-40 30 9 44-43 25 10 36-35" fill="none" stroke="#103746" stroke-width="12" stroke-linejoin="round"/>
<path d="M93 157l43-40 30 9 44-43 25 10 36-35" fill="none" stroke="#ffbc7d" stroke-width="6" stroke-linejoin="round"/>
<g fill="#fff1cb" stroke="#e6805f" stroke-width="3"><circle cx="93" cy="157" r="7"/><circle cx="136" cy="117" r="6"/><circle cx="166" cy="126" r="6"/><circle cx="210" cy="83" r="6"/><circle cx="235" cy="93" r="6"/><circle cx="271" cy="58" r="7"/></g>
<circle cx="271" cy="58" r="14" fill="none" stroke="#ffbc7d" stroke-width="2" class="globe"/>
""",
)
