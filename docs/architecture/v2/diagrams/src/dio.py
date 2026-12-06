"""Tiny draw.io XML builder with the MatchPass v2 palette."""
from xml.sax.saxutils import escape
import html

PAL = dict(
    node_fill="#f1f3f5", stroke="#343a40", text="#212529",
    store_fill="#ffffff", tb="#c92a2a", zone_fill="#f8f9fa", zone_stroke="#868e96",
    edge="#495057",
)

class Diagram:
    def __init__(self, name, title=None):
        self.name = name
        self.cells = []
        self.ids = set()
        self.geo = {}
        self.title = title

    def _add(self, cid, xml, geo=None, kind=None):
        assert cid not in self.ids, cid
        self.ids.add(cid)
        self.cells.append(xml)
        if geo:
            self.geo[cid] = (geo, kind)

    @staticmethod
    def _v(label):
        # labels: plain text, \n for line breaks
        return escape(html.escape(label, quote=False)).replace("\n", "&lt;br&gt;").replace('"', "&quot;")

    def node(self, cid, label, x, y, w=170, h=56, kind="proc", parent="1", extra=""):
        base = f"whiteSpace=wrap;html=1;fontFamily=Helvetica;fontSize=12;fontColor={PAL['text']};strokeColor={PAL['stroke']};"
        if kind == "proc":
            st = base + f"rounded=0;fillColor={PAL['node_fill']};"
        elif kind == "ext":
            st = base + f"rounded=1;arcSize=40;fillColor={PAL['node_fill']};"
        elif kind == "store":
            st = base + f"shape=cylinder3;size=7;boundedLbl=1;fillColor={PAL['store_fill']};"
        elif kind == "actor":
            st = base + f"rounded=1;arcSize=40;fillColor={PAL['node_fill']};fontStyle=1;"
        elif kind == "note":
            st = f"text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontFamily=Helvetica;fontSize=11;fontColor={PAL['text']};"
        elif kind == "title":
            st = f"text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontFamily=Helvetica;fontSize=14;fontStyle=1;fontColor={PAL['text']};"
        st += extra
        self._add(cid, f'<mxCell id="{cid}" value="{self._v(label)}" style="{st}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>', (x, y, w, h), kind)

    def group(self, cid, label, x, y, w, h, kind="tb"):
        if kind == "tb":
            st = f"rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor={PAL['tb']};strokeWidth=1.5;dashed=1;dashPattern=8 4;verticalAlign=top;align=left;spacingLeft=8;spacingTop=2;fontFamily=Helvetica;fontSize=12;fontStyle=1;fontColor={PAL['tb']};container=0;"
        else:
            st = f"rounded=0;whiteSpace=wrap;html=1;fillColor={PAL['zone_fill']};strokeColor={PAL['zone_stroke']};verticalAlign=top;align=left;spacingLeft=8;spacingTop=2;fontFamily=Helvetica;fontSize=12;fontColor={PAL['text']};container=0;"
        self._add(cid, f'<mxCell id="{cid}" value="{self._v(label)}" style="{st}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>', (x, y, w, h), "group")

    def edge(self, cid, src, tgt, label="", pts=None, dashed=False, both=False, exit=None, entry=None, style="ortho", lpos=None, extra=""):
        st = f"html=1;rounded=0;strokeColor={PAL['edge']};fontColor={PAL['text']};fontFamily=Helvetica;fontSize=11;labelBackgroundColor=#ffffff;endArrow=block;endFill=1;"
        st += "edgeStyle=orthogonalEdgeStyle;" if style == "ortho" else ""
        if dashed: st += "dashed=1;"
        if both: st += "startArrow=block;startFill=1;"
        if exit: st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry: st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        st += extra
        geo = '<mxGeometry relative="1" as="geometry">'
        if lpos is not None:
            geo = f'<mxGeometry x="{lpos}" relative="1" as="geometry">'
        if pts:
            geo += '<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts) + '</Array>'
        geo += '</mxGeometry>'
        self._add(cid, f'<mxCell id="{cid}" value="{self._v(label)}" style="{st}" edge="1" parent="1" source="{src}" target="{tgt}">{geo}</mxCell>')

    def line(self, cid, x1, y1, x2, y2, label="", dashed=False, arrow=True, extra=""):
        st = f"html=1;rounded=0;strokeColor={PAL['edge']};fontColor={PAL['text']};fontFamily=Helvetica;fontSize=11;labelBackgroundColor=#ffffff;"
        st += "endArrow=block;endFill=1;" if arrow else "endArrow=none;"
        if dashed: st += "dashed=1;"
        st += extra
        self._add(cid, f'<mxCell id="{cid}" value="{self._v(label)}" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')

    def xml(self):
        body = "".join(self.cells)
        return (f'<mxfile host="MatchPass generator" type="device"><diagram id="{self.name}" name="{escape(self.name)}">'
                f'<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" background="#ffffff">'
                f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>')

    def overlaps(self):
        """Pairs of non-group shapes whose boxes intersect, and shapes crossing a group edge."""
        out = []
        items = [(k, g, t) for k, (g, t) in self.geo.items() if t not in ("group", "note", "title")]
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (a, (ax, ay, aw, ah), _), (b, (bx, by, bw, bh), _) = items[i], items[j]
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                    out.append(f"shape overlap: {a} / {b}")
        groups = [(k, g) for k, (g, t) in self.geo.items() if t == "group"]
        for k, (x, y, w, h), _ in items:
            for gk, (gx, gy, gw, gh) in groups:
                inside = gx <= x and x + w <= gx + gw and gy <= y and y + h <= gy + gh
                outside = x + w <= gx or gx + gw <= x or y + h <= gy or gy + gh <= y
                if not inside and not outside:
                    out.append(f"crosses group edge: {k} / {gk}")
        return out

    def save(self, path):
        open(path, "w").write(self.xml())

def sequence(name, participants, steps, col_w=190, top=60, row_h=44, title=None, notes_w=0, panel=True):
    """participants: [(id, label)]; steps: list of (kind, a, b, label) with kind in msg, reply, self, note, refuse"""
    d = Diagram(name)
    x0 = 20
    n = len(participants)
    xs = {}
    head_h = 50
    total_h = top + head_h + 20 + row_h * len(steps) + 30
    width = x0 * 2 + col_w * n
    if title:
        d.node("title", title, x0, 10, width - 2 * x0, 30, kind="title")
    for i, (pid, label) in enumerate(participants):
        cx = x0 + col_w * i + col_w / 2
        xs[pid] = cx
        d.node(f"h_{pid}", label, cx - (col_w - 30) / 2, top, col_w - 30, head_h, kind="actor" if pid.startswith("u_") else "proc")
        d.line(f"l_{pid}", cx, top + head_h, cx, total_h, arrow=False, dashed=True, extra="strokeColor=#adb5bd;")
    y = top + head_h + 30
    for k, (kind, a, b, label) in enumerate(steps):
        num = f"{k + 1}. "
        if kind in ("msg", "reply", "refuse"):
            x1, x2 = xs[a], xs[b]
            extra = ""
            if kind == "refuse":
                extra = "strokeColor=#c92a2a;fontColor=#c92a2a;"
            d.line(f"s{k}", x1, y, x2, y, num + label, dashed=(kind == "reply"), extra=extra + "verticalAlign=bottom;labelBackgroundColor=#ffffff;")
        elif kind == "self":
            cx = xs[a]
            d.node(f"s{k}", num + label, cx - (col_w - 24) / 2, y - 16, col_w - 24, 32, kind="proc", extra="fontSize=11;")
        elif kind == "note":
            # note spanning from a to b
            xa, xb = sorted([xs[a], xs[b]])
            d.node(f"s{k}", label, xa - 110, y - 18, xb - xa + 220, 40, kind="proc", extra="fontSize=11;fillColor=#ffffff;dashed=1;")
        y += row_h
    return d

def route(d, cid, src, tgt, a, b, mids=(), label="", lpos=None, dashed=False, both=False, extra=""):
    """Polyline edge: a and b are absolute points on the src and tgt borders; mids are absolute bends."""
    (sx, sy, sw, sh), _ = d.geo[src]
    (tx, ty, tw, th), _ = d.geo[tgt]
    ex = (round((a[0]-sx)/sw, 4), round((a[1]-sy)/sh, 4))
    en = (round((b[0]-tx)/tw, 4), round((b[1]-ty)/th, 4))
    d.edge(cid, src, tgt, label, pts=list(mids), exit=ex, entry=en, style="none", lpos=lpos, dashed=dashed, both=both, extra=extra)

def side(d, nid, s, f=0.5):
    """Absolute point on a node side: s in l,r,t,b; f = fraction along the side."""
    (x, y, w, h), _ = d.geo[nid]
    return {"l": (x, y + h * f), "r": (x + w, y + h * f), "t": (x + w * f, y), "b": (x + w * f, y + h)}[s]
