"""Print layouts for the final report and the presentation handout."""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
import reportlab

INK = "#142C3C"
TEAL = "#0C5B60"
ORANGE = "#974219"
MUTED = "#415B66"
FAINT = "#CFDAD9"
PAPER = "#F6F8F6"
WHITE = "#FFFFFF"

def register_fonts():
    candidates = [
        ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
         "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
         "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
    ]
    base = Path(reportlab.__file__).resolve().parent / "fonts"
    candidates.append(tuple(str(base / n) for n in ("Vera.ttf", "VeraBd.ttf", "Vera.ttf")))
    for files in candidates:
        if all(Path(x).is_file() for x in files):
            for name, path in zip(("Body", "Bold", "Serif"), files):
                pdfmetrics.registerFont(TTFont(name, path))
            pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")
            return

register_fonts()

class Sheet:
    def __init__(self, path, size, title, author="Tilak Bhansali"):
        self.w, self.h = size
        self.c = canvas.Canvas(str(path), pagesize=size, pageCompression=1)
        self.c.setAuthor(author)
        self.c.setTitle(title)
        self.n = 0

    def fill(self, color):
        self.c.setFillColor(HexColor(color))

    def line(self, x, top, x2, top2, col=FAINT, lw=.75, dash=None):
        self.c.saveState()
        self.c.setStrokeColor(HexColor(col))
        self.c.setLineWidth(lw)
        if dash:
            self.c.setDash(dash)
        self.c.line(x, self.h-top, x2, self.h-top2)
        self.c.restoreState()

    def rect(self, x, top, w, h, col):
        self.fill(col)
        self.c.rect(x, self.h-top-h, w, h, stroke=0, fill=1)

    def label(self, x, top, value, size=10, col=TEAL, font="Bold"):
        self.fill(col)
        self.c.setFont(font, size)
        self.c.drawString(x, self.h-top-size, str(value))

    def p(self, x, top, w, value, size=11, lead=None, col=INK, font="Body"):
        lead = lead if lead is not None else size*1.5
        style = ParagraphStyle("print", fontName=font, fontSize=size, leading=lead,
                              textColor=HexColor(col), spaceAfter=0, splitLongWords=False)
        p = Paragraph(value, style)
        _, height = p.wrap(w, self.h)
        bottom = top + height
        if bottom > self.h-15:
            raise ValueError(f"Page {self.n}: overflow at {bottom:.1f}: {value[:60]}")
        p.drawOn(self.c, x, self.h-bottom)
        return bottom

    def image(self, path, x, top, w, h, crop=None):
        """Place a screenshot, optionally cropping it to a normalized plot region."""
        with Image.open(path) as original:
            source = original
            if crop is not None:
                x0, y0, x1, y1 = crop
                width, height = original.size
                source = original.crop((round(x0 * width), round(y0 * height),
                                        round(x1 * width), round(y1 * height)))
            iw, ih = source.size
            scale = min(w/iw, h/ih)
            dw, dh = iw*scale, ih*scale
            self.c.drawImage(ImageReader(source), x+(w-dw)/2, self.h-top-dh,
                             dw, dh, mask="auto")
        return top+dh

    def table(self, x, top, widths, rows, size=9.5, head_size=8.6, lead=None,
              heading=True, pad=7, first_bold=True):
        y=top
        for i, row in enumerate(rows):
            is_head = i==0 and heading
            xs=x
            heights=[]
            for j,(val,width) in enumerate(zip(row,widths)):
                col=TEAL if is_head else INK
                font="Bold" if is_head or (j==0 and first_bold) else "Body"
                s=head_size if is_head else size
                bottom=self.p(xs+3,y+pad,width-9,val,s,lead or s*1.45,col,font)
                xs+=width
                heights.append(bottom)
            y=max(heights)+pad
            self.line(x,y,x+sum(widths),y,TEAL if is_head else FAINT,1 if is_head else .65)
        return y

    def page(self, section, title, intro=None):
        self.n+=1
        self.label(48,35,"FLIGHTLENS",9,TEAL)
        self.label(125,35,"/  INFORMATION VISUALIZATION",9,MUTED)
        self.line(48,60,self.w-48,60)
        self.label(48,78,section.upper(),9,TEAL)
        y=self.p(48,97,self.w-96,title,25,32,INK,"Serif")
        if intro:
            y=self.p(48,y+12,self.w-96,intro,11.5,17,MUTED)
        return y+20

    def finish(self):
        self.line(48,self.h-47,self.w-48,self.h-47)
        self.label(48,self.h-37,"TILAK BHANSALI   /   NYU TANDON",8,MUTED)
        self.label(self.w-67,self.h-37,f"{self.n:02d}",9,TEAL)
        self.c.showPage()

    def slide(self, title, category):
        self.n+=1
        self.label(48,32,category.upper(),13,TEAL)
        return self.p(48,62,self.w-96,title,32,41,INK,"Serif")+20

    def slidefinish(self):
        self.line(48,self.h-40,self.w-48,self.h-40)
        self.label(48,self.h-32,"FLIGHTLENS  /  TILAK BHANSALI",10,MUTED)
        self.label(self.w-67,self.h-32,f"{self.n:02d}",10,TEAL)
        self.c.showPage()

    def save(self):
        self.c.save()

def link(label, url):
    return f'<link href="{escape(url, {chr(34): "&quot;"})}" color="{TEAL}"><u>{escape(label)}</u></link>'
