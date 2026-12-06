"""Divine Dissonance SVG, Python standard library only.
Each layer uses a continued-fraction convergent of pi, not pi itself,
to determine the area of its square. No image model or randomness.
"""
import math
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

# Decimal digits used only to generate rational convergents.
PI = '3.141592653589793238462643383279502884197169399375105820974944592307816406286'

def convergents(n):
    with localcontext() as ctx:
        ctx.prec = 85
        x = Decimal(PI)
        p0,p1,q0,q1 = 0,1,1,0
        for _ in range(n):
            a = int(x)
            p0,p1 = p1,a*p1+p0
            q0,q1 = q1,a*q1+q0
            yield Fraction(p1,q1)
            if x == a: return
            x = 1/(x-a)

def render(depth=22, turn=17, shrink=.80):
    if not 1 <= depth <= 30 or not 0 < shrink < 1:
        raise ValueError("Invalid depth or contraction")
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1000" viewBox="0 0 1200 1000">',
         '<rect width="1200" height="1000" fill="white"/>',
         '<g fill="none" stroke="black" stroke-linejoin="miter">']
    def circle(x,y,r,w):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke-width="{w}"/>')
    # The thinker and its thought trail.
    circle(190,805,105,7)
    out.append('<circle cx="190" cy="805" r="13" fill="black" stroke="none"/>')
    for x,y,r in [(290,692,12),(334,650,19),(385,600,29)]: circle(x,y,r,4)
    # Cloud-shaped outline, drawn as a single continuous path.
    out.append('<path d="M 440 580 C 350 570 335 480 380 427 C 310 350 355 252 426 240 C 397 150 480 88 565 111 C 608 28 727 32 781 98 C 876 50 956 114 950 183 C 1054 174 1113 251 1084 328 C 1165 384 1130 478 1060 507 C 1060 598 964 645 886 613 C 826 687 714 679 660 624 C 566 674 476 645 440 580 Z" stroke-width="5"/>')
    cx,cy=746,356
    # Each square targets the area of its associated circle, with a rational error.
    for i,p in enumerate(convergents(depth)):
        r=185*shrink**i
        side=r*math.sqrt(float(p))
        angle=i*turn
        w=max(.32,4.2*shrink**(i*.75))
        out.append(f'<g transform="translate({cx} {cy}) rotate({angle:.8f})"><!-- iteration {i+1}: pi ~ {p} -->')
        circle(0,0,round(r,7),round(w,7))
        out.append(f'<rect x="{-side/2:.8f}" y="{-side/2:.8f}" width="{side:.8f}" height="{side:.8f}" stroke-width="{w:.8f}"/>')
        # Stair treads mark the top edge; each tread is a small right-angle step.
        # The sign of the approximation error reverses the tread direction.
        sign=1 if p<Fraction(PI) else -1
        step=side/12; rise=step*.30
        pts=[(-side/2,-side/2)]
        for j in range(12):
            x=-side/2+(j+1)*step; y=-side/2+sign*((j+1)%3)*rise
            pts.extend([(x,pts[-1][1]),(x,y)])
        out.append('<polyline points="'+' '.join(f'{x:.7f},{y:.7f}' for x,y in pts)+f'" stroke-width="{w*.55:.7f}"/>')
        out.append('</g>')
    out.extend(['</g>','</svg>'])
    return '\n'.join(out)


# Fixed exhibition edition; change only when developing another edition.
DEPTH, TURN, SHRINK = 22, 17, 0.80
WIDTH, HEIGHT, DPI = 5400, 4500, 300

def export(directory="output"):
    import cairosvg
    from PIL import Image
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    svg = render(DEPTH, TURN, SHRINK)
    (folder / "work01.svg").write_text(svg, encoding="utf-8")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(folder / "work01.png"), output_width=WIDTH, output_height=HEIGHT)
    with Image.open(folder / "work01.png") as im:
        rgb = im.convert("RGB")
        rgb.save(folder / "work01.png", dpi=(DPI,DPI))
        rgb.save(folder / "work01.jpg", quality=97, subsampling=0, dpi=(DPI,DPI))
    return svg

if __name__ == "__main__":
    svg = export()
    try:
        from IPython.display import SVG, display
        from IPython import get_ipython
        if get_ipython() is not None:
            display(SVG(data=svg))
    except ImportError:
        pass
    print("Exported anonymous work files in output/")
