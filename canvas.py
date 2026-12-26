"""Tiny deterministic raster canvas (stdlib only).

Draws at 2x supersampling in a 1024x1024 design space, then box-downsamples.
All primitives are scanline based so a full illustration renders in seconds.
"""
import math
import struct
import zlib

S = 2          # supersample factor
W = 1024       # design width
H = 1024       # design height


def _clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


class Canvas:
    def __init__(self):
        self.w = W * S
        self.h = H * S
        self.px = bytearray(self.w * self.h * 3)

    # ---- low level -----------------------------------------------------
    def _row(self, x0, x1, y, color, alpha=1.0):
        if y < 0 or y >= self.h:
            return
        if x0 > x1:
            x0, x1 = x1, x0
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        base = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        r, g, b = color
        if alpha >= 0.999:
            self.px[base:base + n * 3] = bytes((r, g, b)) * n
        else:
            ia = 1.0 - alpha
            seg = self.px[base:base + n * 3]
            out = bytearray(n * 3)
            for i in range(n):
                j = i * 3
                out[j] = int(seg[j] * ia + r * alpha)
                out[j + 1] = int(seg[j + 1] * ia + g * alpha)
                out[j + 2] = int(seg[j + 2] * ia + b * alpha)
            self.px[base:base + n * 3] = out

    def vgradient(self, top, bottom, y0=0, y1=H):
        for yy in range(int(y0 * S), int(y1 * S)):
            t = (yy / S - y0) / max(1.0, (y1 - y0))
            c = tuple(_clamp(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            self._row(0, self.w - 1, yy, c)

    # ---- shapes --------------------------------------------------------
    def rect(self, x, y, w, h, color, alpha=1.0):
        for yy in range(int(y * S), int((y + h) * S)):
            self._row(x * S, (x + w) * S - 1, yy, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        y0, y1 = int(cy - ry), int(cy + ry)
        for yy in range(y0, y1 + 1):
            t = (yy - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._row(cx - dx, cx + dx, yy, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, rx, ry, width, color, alpha=1.0, a0=0.0, a1=360.0):
        steps = max(24, int(abs(a1 - a0) * 1.2))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._row(nodes[i], nodes[i + 1], yy, color, alpha)

    def rounded_rect(self, x, y, w, h, r, color, alpha=1.0):
        self.rect(x + r, y, w - 2 * r, h, color, alpha)
        self.rect(x, y + r, w, h - 2 * r, color, alpha)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color, alpha)

    def thick_path(self, pts, w0, w1, color, alpha=1.0):
        """Polyline with linearly tapering width, round joints via circles."""
        total = 0.0
        segs = []
        for i in range(len(pts) - 1):
            d = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            segs.append(d)
            total += d
        done = 0.0
        for i, d in enumerate(segs):
            steps = max(2, int(d / 3))
            for k in range(steps + 1):
                t = k / steps
                x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t
                y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
                frac = (done + d * t) / total if total else 0
                r = (w0 + (w1 - w0) * frac) / 2
                self.circle(x, y, r, color, alpha)
            done += d

    def glow(self, cx, cy, r, color, strength=0.35):
        for i in range(14, 0, -1):
            self.ellipse(cx, cy, r * i / 14, r * i / 14, color,
                         alpha=strength / 14)

    # ---- output --------------------------------------------------------
    def to_png_bytes(self):
        # 2x box downsample with mild posterize (helps PNG size, invisible)
        src, sw = self.px, self.w
        out_rows = []
        for y in range(H):
            row = bytearray(W * 3)
            r0 = (2 * y) * sw * 3
            r1 = (2 * y + 1) * sw * 3
            for x in range(W):
                j = x * 6
                o = x * 3
                for c in range(3):
                    v = (src[r0 + j + c] + src[r0 + j + 3 + c] +
                         src[r1 + j + c] + src[r1 + j + 3 + c] + 2) >> 2
                    row[o + c] = (v // 3) * 3
            out_rows.append(bytes(row))
        raw = b"".join(b"\x00" + r for r in out_rows)
        comp = zlib.compress(raw, 9)

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def bezier(p0, p1, p2, p3, n=42):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def arc_pts(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]
