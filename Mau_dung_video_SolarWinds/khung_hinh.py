"""Mẫu khung hình của video SolarWinds/SUNBURST."""

from functools import lru_cache
from pathlib import Path
from math import atan2, cos, hypot, pi, sin
from bisect import bisect_right
from subprocess import Popen, PIPE

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1600, 900, 24
BG = "#0A1321"
TOP = "#101D30"
PANEL = "#111F31"
SUB = "#14263B"
EDGE = "#31465D"
FAINT = "#23354A"
INK = "#F3F7FE"
TEXT = "#C9D6E7"
DIM = "#A2B5CC"
BLUE = "#8AB9FF"
MINT = "#77E7BF"
GOLD = "#FFD187"
RED = "#FFA39B"
CHAPTERS = [(0, "Tấn công"), (100, "Phòng thủ"), (200, "Ứng cứu"), (255, "So sánh")]
EVENTS = (
    ("09:00:00", "MH-ORION-01", "Nạp thư viện", "mh-telemetry.dll", "Bất thường"),
    ("09:12:00", "MH-ORION-01", "Truy vấn DNS", "sync.minhhai.example", "Ngoài chính sách"),
)
TITLE = {
    "supply": ("Gói cập nhật mang theo SUNBURST", "Vụ việc SolarWinds Orion năm 2020"),
    "install": ("Bản cập nhật đến Minh Hải", "Kịch bản giả định · Trước khi áp dụng phòng thủ"),
    "logs": ("Hai sự kiện trên cùng máy chủ", "Minh Hải · Nhật ký tổng hợp"),
    "outbound": ("Kết nối ra ngoài đi qua", "Minh Hải · Trước khi áp dụng phòng thủ"),
    "risk": ("Đường tới vùng quản trị danh tính", "Minh Hải · Trước khi áp dụng phòng thủ"),
    "replay": ("Phát lại cùng bản cập nhật", "Minh Hải · Sau khi áp dụng phòng thủ"),
    "block": ("Chặn kết nối tại cổng mạng", "Minh Hải · Sau khi áp dụng phòng thủ"),
    "siem": ("SIEM ghép hai sự kiện", "Minh Hải · Sau khi áp dụng phòng thủ"),
    "segment": ("Giới hạn đường quản trị danh tính", "Minh Hải · Sau khi áp dụng phòng thủ"),
    "verify": ("SOC xác minh cảnh báo", "Minh Hải · Hồ sơ sự cố MH-014"),
    "isolate": ("Cô lập máy chủ và bảo toàn nhật ký", "Minh Hải · Hồ sơ sự cố MH-014"),
    "identity": ("Rà soát hệ thống danh tính", "Minh Hải · Hồ sơ sự cố MH-014"),
    "restore": ("Khôi phục Orion từ nguồn sạch", "Minh Hải · Hồ sơ sự cố MH-014"),
    "compare": ("Minh Hải trước và sau phòng thủ", "Cùng máy chủ · Cùng bản cập nhật · Cùng hai sự kiện"),
    "close": ("Minh Hải trước và sau phòng thủ", "Cùng máy chủ · Cùng bản cập nhật · Cùng hai sự kiện"),
}


MAC_FONTS = Path("/System/Library/Fonts")
WIN_FONTS = Path("C:/Windows/Fonts")
# Windows không có Avenir Next / SF Mono: dùng Segoe UI và Consolas (đều đủ dấu tiếng Việt)
WIN_STYLE = {"bold": "segoeuib.ttf", "demi": "seguisb.ttf", "body": "segoeui.ttf", "mono": "consola.ttf"}


@lru_cache(maxsize=40)
def font(size, style):
    if (MAC_FONTS / "Avenir Next.ttc").exists():
        if style == "mono":
            # SF Mono có đủ chữ hoa tiếng Việt (Menlo thiếu Ủ, Ả, Ố…)
            return ImageFont.truetype(str(MAC_FONTS / "SFNSMono.ttf"), size)
        index = {"bold": 0, "demi": 2, "body": 5}[style]
        return ImageFont.truetype(str(MAC_FONTS / "Avenir Next.ttc"), size, index=index)
    return ImageFont.truetype(str(WIN_FONTS / WIN_STYLE[style]), size)


@lru_cache(maxsize=1024)
def width(s, size, style="body"):
    return font(size, style).getlength(s)


@lru_cache(maxsize=128)
def wrap(s, limit, size, style="body"):
    lines = []
    line = ""
    for word in s.split():
        proposed = f"{line} {word}".strip()
        if line and width(proposed, size, style) > limit:
            lines.append(line)
            line = word
        else:
            line = proposed
    return lines + [line]


def blend(a, b, fraction):
    a = tuple(bytes.fromhex(a.lstrip("#")))
    b = tuple(bytes.fromhex(b.lstrip("#")))
    return tuple(round(x + (y - x) * fraction) for x, y in zip(a, b))


def limit(x):
    return min(1, max(0, x))


def ease(x):
    x = limit(x)
    return x * x * (3 - 2 * x)


class Frame:
    def __init__(self, image):
        self.image = image
        self.d = ImageDraw.Draw(image)

    def text(self, xy, s, size=28, fill=INK, style="body", anchor="lm"):
        self.d.text(xy, s, font=font(size, style), fill=fill, anchor=anchor)

    def lines(self, xy, lines, size, spacing, fill=INK, style="body", anchor="lm"):
        for i, line in enumerate(lines):
            self.text((xy[0], xy[1] + i * spacing), line, size, fill, style, anchor)

    def rect(self, box, fill=PANEL, edge=EDGE, radius=20, stroke=1):
        self.d.rounded_rectangle(box, radius=radius, fill=fill, outline=edge, width=stroke)

    def line(self, pts, fill=EDGE, weight=2):
        self.d.line(pts, fill=fill, width=weight, joint="curve")

    def dot(self, x, y, r, color):
        self.d.ellipse((x-r, y-r, x+r, y+r), fill=color)

    def chip(self, x, y, text, color=MINT, size=21, dot=True):
        margin = 35 if dot else 16
        w = width(text, size, "demi") + margin + 16
        self.rect((x, y, x+w, y+39), blend(SUB, color, .08), blend(EDGE, color, .34), 11)
        if dot:
            self.dot(x+17, y+19, 3.2, color)
        self.text((x+margin, y+19), text, size, color, "demi")
        return w

    def icon(self, x, y, kind, color=BLUE, tile=68):
        half = tile / 2
        self.rect((x-half, y-half, x+half, y+half), SUB, blend(EDGE, color, .32), 14)
        if kind == "server":
            for dy in (-9, 10):
                self.rect((x-19, y+dy-7, x+19, y+dy+7), None, color, 3, 2)
                self.dot(x+10, y+dy, 1.8, color)
        elif kind == "package":
            self.line([(x-17,y-8),(x,y-16),(x+17,y-8),(x+17,y+10),(x,y+18),(x-17,y+10),(x-17,y-8),(x,y),(x+17,y-8)],color,2)
            self.line([(x,y),(x,y+18)],color,2)
        elif kind == "shield":
            self.line([(x,y-18),(x+16,y-12),(x+14,y+6),(x,y+18),(x-14,y+6),(x-16,y-12),(x,y-18)],color,2)
            self.line([(x-7,y),(x-2,y+6),(x+8,y-6)],color,3)
        elif kind == "network":
            self.line([(x-12,y+9),(x,y-10),(x+13,y+9),(x-12,y+9)],color,2)
            for a,b in [(-12,9),(0,-10),(13,9)]:
                self.dot(x+a,y+b,5,color)
        elif kind == "lock":
            self.d.arc((x-10,y-18,x+10,y+3),180,360,fill=color,width=3)
            self.rect((x-15,y-3,x+15,y+18),None,color,4,2)
            self.dot(x,y+7,2.5,color)
        elif kind == "person":
            self.d.ellipse((x-7,y-17,x+7,y-3),outline=color,width=2)
            self.d.arc((x-18,y+1,x+18,y+26),180,360,fill=color,width=2)
        elif kind == "check":
            self.line([(x-13,y),(x-4,y+9),(x+14,y-9)],color,4)
        elif kind == "dns":
            self.d.ellipse((x-16,y-16,x+16,y+16),outline=color,width=2)
            self.d.ellipse((x-8,y-16,x+8,y+16),outline=color,width=2)
            self.line([(x-16,y),(x+16,y)],color,2)
        else:
            self.rect((x-14,y-17,x+14,y+17), None, color, 3, 2)
            for dy in (-7,0,7):
                self.line([(x-7,y+dy),(x+7,y+dy)],color,2)

    def arrow(self, x0, y0, x1, y1, color=BLUE, progress=1, dashed=False):
        p = limit(progress)
        dx, dy = x1-x0, y1-y0
        distance = hypot(dx,dy)
        if distance*p < 1:
            return
        ux,uy = dx/distance,dy/distance
        end = (x0+dx*p,y0+dy*p)
        if dashed:
            for i in range(0,int(distance*p),17):
                a,b = i,min(i+9,distance*p)
                self.line([(x0+ux*a,y0+uy*a),(x0+ux*b,y0+uy*b)],color,3)
        else:
            self.line([(x0,y0),end],color,3)
        angle = atan2(dy,dx)
        self.d.polygon([end,(end[0]-12*cos(angle-.49),end[1]-12*sin(angle-.49)),
                        (end[0]-12*cos(angle+.49),end[1]-12*sin(angle+.49))],fill=color)

    def pulse(self, x0, y0, x1, y1, t, color=BLUE, period=2.5):
        p = (t % period) / period
        x = x0 + (x1 - x0) * p
        y = y0 + (y1 - y0) * p
        self.dot(x,y,11,blend(BG,color,.31))
        self.dot(x,y,5,color)

    def stop(self, x, y, color=RED, t=0):
        pulse = 22 + 5 * (1 + sin(t * 3))
        self.d.ellipse((x-pulse,y-pulse,x+pulse,y+pulse),outline=blend(PANEL,color,.28),width=2)
        self.dot(x,y,19,blend(PANEL,color,.60))
        self.dot(x,y,16,PANEL)
        for a in [-1,1]:
            self.line([(x-6,y-6*a),(x+6,y+6*a)],color,3)


@lru_cache(maxsize=1)
def backdrop():
    img = Image.new("RGB",(W,H),BG)
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line((0,y,W,y),fill=blend(BG,TOP,.64*(1-y/H)))
    for x in range(40,W,48):
        d.line((x,96,x,730),fill="#152236")
    for y in range(110,735,48):
        d.line((42,y,1558,y),fill="#152236")
    return img


def chrome(kind, start):
    f = Frame(backdrop().copy())
    f.line([(72,94),(1528,94)],FAINT)
    f.rect((1335,34,1528,75),blend(SUB,GOLD,.08),blend(EDGE,GOLD,.4),12)
    f.dot(1361,54,4.5,GOLD)
    f.text((1432,54),"Mô phỏng",24,GOLD,"demi","mm")
    if kind != "open":
        f.text((73,54),"SOLARWINDS / SUNBURST",20,BLUE,"demi")
        main, detail = TITLE[kind]
        f.text((72,152),main,57,INK,"bold")
        f.text((75,213),detail,24,DIM,"body")
    x0, x1 = 75, 1352
    f.line([(x0,849),(x1,849)],EDGE,3)
    for chapter, label in CHAPTERS:
        x = x0 + (x1-x0)*chapter/285
        active = chapter == CHAPTERS[bisect_right([s for s,l in CHAPTERS], start)-1][0]
        f.dot(x,849,5.5,MINT if active else EDGE)
        f.text((x,875),label,18,MINT if active else DIM,"demi")
    f.text((1527,875),"04:45",18,DIM,"mono","rm")
    return f.image


def panel(f, box, name=None, color=DIM):
    f.rect(box)
    if name:
        f.text((box[0]+25,box[1]+29),name,20,color,"demi")
        f.line([(box[0]+1,box[1]+57),(box[2]-1,box[1]+57)],EDGE)


def node(f, box, title, sub, icon, color=BLUE):
    f.rect(box,PANEL,blend(EDGE,color,.22),19)
    x,y = box[0]+50,(box[1]+box[3])/2
    f.icon(x,y,icon,color,58)
    f.text((x+43,y-13),title,25,INK,"demi")
    f.text((x+43,y+18),sub,19,DIM)


def install(f, kind, t, c):
    opening = kind == "open"
    replay = kind == "replay"
    if opening:
        f.text((800,153),"Máy chủ Orion",64,INK,"bold","mm")
        f.text((800,214),"Trạng thái cài đặt bản cập nhật",27,DIM,"body","mm")
    x0,x1 = (307,1293) if opening else (225,1375)
    panel(f,(x0,285,x1,672),"Trình cài đặt Orion",BLUE)
    f.icon(x0+82,412,"package",BLUE,78)
    f.text((x0+151,389),"Bản cập nhật Orion",38,INK,"bold")
    f.text((x0+152,437),("MÁY CHỦ KHÁCH HÀNG" if opening else "MINH HẢI  /  MH-ORION-01"),20,DIM,"mono")
    complete = ease((t+.20)/.8) if opening else ease((t-.7)/2.9)
    f.rect((x0+45,502,x1-45,513),EDGE,None,5)
    progress = .98 + .02 * complete if opening else complete
    f.rect((x0+45,502,x0+45+(x1-x0-90)*max(progress,.016),513),MINT if complete>.98 else BLUE,None,5)
    f.text((x1-45,543),f"{round(progress*100)}%",21,MINT if complete>.98 else BLUE,"mono","rm")
    w1 = f.chip(x0+45,568,"Chữ ký hợp lệ",MINT)
    if complete>.97:
        w2 = f.chip(x0+45+w1+14,568,"Đã cài bản cập nhật",BLUE)
        if kind=="install" and t>=4.2:
            f.chip(x0+45+w1+w2+28,568,"SUNBURST ngủ chờ 12–14 ngày",GOLD)
    if kind=="install" and len(c)>1 and t>=c[1]["start"]+2.5:
        f.text((x0+45,640),"Chữ ký chỉ bảo vệ gói từ lúc ký, không chứng minh mã trước khi ký là sạch.",21,TEXT)
    if replay:
        f.text((x1-45,588),"Phát lại cùng máy chủ và gói cập nhật",21,TEXT,"body","rm")


def supply(f,t,c):
    boxes = [(72,304,460,528),(606,304,994,528),(1140,304,1528,528)]
    labels = [("Quy trình tạo bản", "phát hành SolarWinds"),("Bản cập nhật Orion",),("Máy chủ khách hàng",)]
    icons = ("network","package","server")
    for i,(x0,y0,x1,y1) in enumerate(boxes):
        panel(f,(x0,y0,x1,y1))
        f.icon(x0+56,y0+55,icons[i],BLUE,58)
        f.lines((x0+24,y0+111),labels[i],27,36,INK,"demi")
    inserted = t>=1.0
    packed = t>=4.0
    signed = t>=7.0
    arrived = t>=12.0
    f.arrow(466,410,598,410,BLUE,ease((t-3.7)/1.1))
    f.arrow(1000,410,1132,410,MINT,ease((t-9.9)/1.55))
    if packed and not arrived:
        f.pulse(1003,410,1126,410,t-9.9,MINT) if t>=9.9 else None
    if inserted:
        f.chip(95,470,"SUNSPOT chèn SUNBURST",GOLD,20)
    if packed:
        f.chip(630,470,"Chứa SUNBURST",GOLD,20)
    if signed:
        f.chip(790,327,"Đã ký số",MINT,19)
    if arrived:
        f.chip(1164,470,"Đã nhận bản cập nhật",MINT,20)
    panel(f,(72,564,1528,695))
    events = [(1.0,"SUNSPOT chèn mã khi build",GOLD),(7.0,"Ký gói cập nhật",MINT),(12.0,"Phân phối qua kênh chính thức",BLUE)]
    for i,(at,name,color) in enumerate(events):
        x = 106 + 478*i
        f.dot(x,606,6,color if t>=at else EDGE)
        f.text((x+16,606),name,24,color if t>=at else DIM,"demi")
    f.text((106,657),"Nguồn · Điều tra SUNSPOT của CrowdStrike và SolarWinds, 11.01.2021",18,DIM)


def event_table(f,y,show_first,show_second,highlight=False):
    panel(f,(72,y,1528,y+229),"Nhật ký sự kiện",BLUE)
    columns = [99,257,493,727,1122]
    for x,name in zip(columns,("THỜI GIAN","MÁY CHỦ","SỰ KIỆN","CHI TIẾT","ĐÁNH DẤU")):
        f.text((x,y+81),name,16,DIM,"demi")
    for i,shown in enumerate((show_first,show_second)):
        row_y = y+103+i*58
        f.rect((87,row_y,1513,row_y+51),blend(SUB,BLUE,.07) if shown else SUB,FAINT,8)
        if not shown:
            continue
        for j,(x,value) in enumerate(zip(columns,EVENTS[i])):
            fill = GOLD if j==4 else (MINT if j==1 and highlight else TEXT)
            style = "mono" if j in (0,1,3) else "demi"
            f.text((x,row_y+25),value,21,fill,style)


def logs(f,kind,t,c):
    blocked = kind=="block"
    first = t>=.85
    second = t>=(c[1]["start"]+.2)
    event_table(f,252,first,second,blocked and second)
    if not blocked:
        panel(f,(72,511,1528,690),"Hàng đợi SOC",DIM)
        f.icon(130,619,"file",DIM,64)
        f.text((186,605),"Chưa có cảnh báo từ hai sự kiện",31,INK,"demi")
        f.text((186,649),"Hai bản ghi vẫn có trong nhật ký.",23,DIM)
        return
    node(f,(72,526,352,651),"MH-ORION-01","Vùng Orion","server")
    node(f,(494,526,852,651),"Cổng mạng","Đích phải được phê duyệt","shield",MINT)
    node(f,(1010,526,1528,651),"Đích bên ngoài",EVENTS[1][3],"dns",GOLD)
    f.arrow(359,588,484,588,BLUE,ease((t-c[2]["start"])/1.2))
    p = ease((t-c[2]["start"]-.7)/1.6)
    if p>=.98:
        f.stop(852,588,RED,t)
        f.chip(493,669,"Kết nối bị chặn · Đích chưa được phê duyệt",RED,19)
    if second:
        f.chip(93,669,"Cảnh báo mới cho SOC",MINT,19)


def outbound(f,t,c):
    panel(f,(72,272,1528,698),"Đường kết nối ra ngoài",BLUE)
    node(f,(106,393,447,542),"MH-ORION-01","Vùng Orion","server")
    node(f,(619,393,971,542),"Cổng mạng","Luồng ra chưa giới hạn","network",GOLD)
    node(f,(1137,393,1495,542),"Đích bên ngoài",EVENTS[1][3],"dns",GOLD)
    f.arrow(453,469,610,469,GOLD,ease((t-.8)/1.6))
    f.arrow(978,469,1129,469,GOLD,ease((t-2.8)/1.8))
    if t>4.6:
        f.pulse(983,469,1121,469,t-4.6,GOLD)
        f.chip(619,590,"Kết nối đi qua",GOLD,24)
    if t>6.0:
        f.text((106,664),"Vụ thật · SUNBURST giấu tên miền nạn nhân trong subdomain của avsvmcloud[.]com (DGA) để kẻ tấn công chọn mục tiêu.",19,DIM)


def identity_path(f,kind,t,c):
    defended = kind=="segment"
    panel(f,(72,270,1528,697),"Đường truy cập quản trị trong mô hình",BLUE)
    node(f,(108,381,469,521),"Vùng Orion","MH-ORION-01","server")
    node(f,(1022,381,1491,521),"Vùng quản trị danh tính","Hệ thống danh tính nội bộ","lock",MINT if defended else GOLD)
    if not defended:
        f.arrow(480,451,1010,451,GOLD,ease((t-.6)/2.0),dashed=True)
        if t>=2.15:
            f.chip(568,400,"Nguy cơ nếu quyền quá rộng",GOLD,21)
            f.text((800,583),"Nét đứt biểu thị đường lan truyền có thể xảy ra.",26,DIM,"body","mm")
        if t>=4.0:
            f.rect((108,615,1491,672),blend(SUB,GOLD,.06),blend(EDGE,GOLD,.3),12)
            f.text((800,643),"Vụ thật · Chiếm AD FS, lấy khóa ký token, tự tạo token SAML (Golden SAML) và vượt qua MFA",21,GOLD,"demi","mm")
        return
    f.line([(795,344),(795,522)],EDGE,2)
    f.text((795,336),"Ranh giới phân đoạn",21,BLUE,"demi","mm")
    f.arrow(480,451,767,451,RED,ease((t-.85)/1.7),dashed=True)
    if t>=2.4:
        f.stop(795,451,RED,t)
        f.chip(536,495,"Luồng quản trị bị chặn",RED,19)
    if t>=c[1]["start"]:
        f.rect((108,551,1491,665),SUB,blend(EDGE,MINT,.25),15)
        f.icon(151,608,"person",MINT,53)
        f.text((194,587),"Quyền tối thiểu · Tài khoản dịch vụ Orion",25,INK,"demi")
        f.text((195,628),"Chỉ cấp quyền giám sát cần thiết",23,MINT)
        if t>=c[2]["start"]:
            f.chip(1045,588,"Quản trị danh tính · Chưa được cấp",GOLD,20)
    if t>30:
        f.dot(1494,299,5,MINT)


def siem(f,t,c):
    event_table(f,251,True,True,True)
    panel(f,(72,500,1528,699),"Tương quan sự kiện trên MH-ORION-01",BLUE)
    start,stop = 131,828
    p = ease((t-2)/2.2)
    f.line([(start,586),(stop,586)],EDGE,3)
    f.line([(start,586),(start+(stop-start)*.4*p,586)],MINT,5)
    f.dot(start,586,6,MINT)
    if t>=2:
        tick = start+(stop-start)*.4
        f.dot(tick,586,6,MINT)
        f.text((tick,621),"09:12",19,MINT,"mono","mm")
    f.dot(stop,586,5,BLUE)
    f.text((start,621),"09:00",19,DIM,"mono","mm")
    f.text((stop,621),"09:30",19,DIM,"mono","mm")
    if t>=c[1]["start"]:
        f.text((start,662),"Cách nhau 12 phút · Cửa sổ tương quan 30 phút",22,TEXT,"demi")
    f.arrow(865,600,963,600,MINT,ease((t-1.2)/1.2))
    f.rect((976,553,1502,675),blend(SUB,MINT,.09),blend(EDGE,MINT,.38),14)
    f.icon(1020,615,"file",MINT,56)
    f.text((1064,595),"Cảnh báo MH-014",28,INK,"bold")
    f.text((1064,638),"Chờ SOC kiểm tra",23,MINT,"demi")


RESPONSE = [("verify","Xác minh"),("isolate","Cô lập và lưu bằng chứng"),("identity","Rà soát danh tính"),("restore","Khôi phục")]
CARDS = {
    "verify": [
        ("file","Nhật ký máy chủ",["09:00:00 · Nạp thư viện", "mh-telemetry.dll"],GOLD),
        ("dns","Nhật ký DNS",["09:12:00 · Truy vấn DNS", "sync.minhhai.example"],GOLD),
        ("shield","Bản ghi cổng mạng",["Đích chưa được phê duyệt","Kết nối bị chặn"],RED),
    ],
    "isolate": [
        ("server","Máy chủ Orion",["MH-ORION-01","Cách ly khỏi mạng sản xuất"],RED),
        ("file","Bản sao nhật ký",["Máy chủ · DNS · Cổng mạng","Giữ mốc thời gian sự kiện"],BLUE),
        ("lock","Kho bằng chứng",["Hồ sơ MH-014","Lưu bản sao để điều tra"],MINT),
    ],
    "identity": [
        ("person","Đăng nhập bất thường",["Phiên cloud không có sự kiện","đăng nhập tương ứng ở AD FS"],BLUE),
        ("shield","Thay đổi đặc quyền",["Vai trò quản trị, chứng thư","ký token, quan hệ liên kết"],GOLD),
        ("network","Phạm vi ảnh hưởng",["Đối chiếu sự kiện trên","các hệ thống liên quan"],MINT),
    ],
    "restore": [
        ("package","Nguồn cài sạch",["Bộ cài đã kiểm chứng"],MINT),
        ("server","Dựng lại Orion",["Thực hiện trong vùng cô lập"],BLUE),
        ("check","Kết nối lại",["Kiểm tra hoạt động trước","khi đưa vào mạng"],MINT),
    ],
}


def response(f,kind,t,c):
    index = next(i for i,(key,_) in enumerate(RESPONSE) if key==kind)
    options = [(72,345),(361,782),(798,1166),(1182,1528)]
    for i,((key,label),(x0,x1)) in enumerate(zip(RESPONSE,options)):
        active = i==index
        f.rect((x0,250,x1,300),blend(PANEL,BLUE,.13) if active else PANEL,
               blend(EDGE,BLUE,.54) if active else EDGE,11)
        f.dot(x0+22,275,4.2,MINT if active else DIM)
        f.text((x0+37,275),label,21,INK if active else DIM,"demi")
    if kind=="verify":
        f.chip(72,326,"Cảnh báo MH-014 · MH-ORION-01",MINT,21)
    elif kind=="identity":
        f.chip(72,326,"Rà soát trước khi đóng sự cố",GOLD,21)
    elif kind=="isolate":
        f.chip(72,326,"MH-ORION-01 · Đã cô lập" if t>=1.6 else "MH-ORION-01 · Đang cô lập",RED,21)
    else:
        f.chip(72,326,"Khôi phục trong môi trường cô lập",MINT,21)

    if kind == "identity":
        starts = [.8, 3.1, c[1]["start"] + .2]
    else:
        starts = {"verify":[.8,2.6,4.9],"isolate":[.8,3.4,6.4],
                  "restore":[.5,2.3,5.6]}[kind]
    for i,(icon,title,detail,color) in enumerate(CARDS[kind]):
        x = 72+i*491
        active = t>=starts[i]
        border = blend(EDGE,color,.46) if active else EDGE
        f.rect((x,399,x+474,640),PANEL,border,17)
        f.icon(x+57,453,icon,color if active else DIM,62)
        f.text((x+26,521),title,27,INK,"bold")
        f.lines((x+27,563),detail,22,32,TEXT if active else DIM)
        if active:
            f.dot(x+440,430,5,color)
            f.rect((x+25,617,x+25+423*ease((t-starts[i])/1.2),621),color,None,2)
    if kind=="verify" and t>=c[1]["start"]:
        f.text((73,675),"Các bản ghi cùng trỏ về MH-ORION-01.",23,MINT,"demi")
    if kind=="identity":
        f.text((73,675),"Tham chiếu · CISA AR21-134A · Thay chứng thư ký token AD FS, reset krbtgt hai lần, thu hồi phiên",18,DIM)
    if kind=="restore" and t>=7.65:
        f.text((73,675),"Đã kiểm tra hoạt động · Kết nối lại có kiểm soát",23,MINT,"demi")


def compare(f,kind,t,c):
    before = [
        ("Kết nối ra ngoài","Đi qua cổng mạng","network",GOLD),
        ("Cảnh báo SOC","Chưa có từ hai sự kiện","file",GOLD),
        ("Đường tới vùng danh tính","Có nguy cơ nếu quyền quá rộng","lock",GOLD),
    ]
    after = [
        ("Kết nối ra ngoài","Bị chặn tại cổng mạng","shield",MINT),
        ("Cảnh báo SOC","Có cảnh báo để SOC kiểm tra","file",MINT),
        ("Đường tới vùng danh tính","Phân đoạn mạng và quyền tối thiểu","lock",MINT),
    ]
    hits = (0, 3.45, 6.60)
    for example, label, x, color in [
        (before,"Trước phòng thủ",72,GOLD),(after,"Sau phòng thủ",812,MINT),
    ]:
        panel(f,(x,255,x+716,706),label,color)
        for i,(title,result,icon,tone) in enumerate(example):
            y = 332+119*i
            enabled = kind=="close" or t>=hits[i]
            edge = blend(EDGE,tone,.35) if enabled else EDGE
            filling = blend(PANEL,tone,.075) if enabled else PANEL
            f.rect((x+17,y,x+699,y+104),filling,edge,13)
            f.icon(x+62,y+52,icon,tone if enabled else DIM,54)
            f.text((x+108,y+30),title,20,DIM,"demi")
            f.text((x+108,y+66),result,27,INK if enabled else TEXT,"bold")
        if kind=="close" and x==812:
            # The three indicators point to the controls present on the same comparison screen.
            for i in range(3):
                f.dot(x+666,384+119*i,8,blend(PANEL,MINT,.45))
                f.dot(x+666,384+119*i,4,MINT)


def subtitle(f,scene,t):
    cues=scene["cues"]
    chosen=next((c for c in cues if c["start"]-.07<=t<=c["end"]+.48),None)
    if not chosen:
        return
    lines=wrap(chosen["text"],1342,30,"demi")
    assert len(lines)<=2, (scene["scene"],lines)
    y = 743 if len(lines)==2 else 752
    f.rect((72,731,1528,822),BG,FAINT,12)
    f.lines((800,y+16),lines,30,36,INK,"demi","mm")


def render(base,scene,seconds):
    f=Frame(base.copy())
    kind, t, c = scene["scene"], seconds-scene["start"], scene["cues"]
    if kind in ("open","install","replay"):
        install(f,kind,t,c)
    elif kind=="supply":
        supply(f,t,c)
    elif kind in ("logs","block"):
        logs(f,kind,t,c)
    elif kind=="outbound":
        outbound(f,t,c)
    elif kind in ("risk","segment"):
        identity_path(f,kind,t,c)
    elif kind=="siem":
        siem(f,t,c)
    elif kind in ("verify","isolate","identity","restore"):
        response(f,kind,t,c)
    else:
        compare(f,kind,t,c)
    subtitle(f,scene,t)
    progress = 75+(1352-75)*seconds/285
    f.line([(75,849),(progress,849)],MINT,3)
    f.dot(progress,849,6,MINT)
    elapsed = int(seconds)
    f.text((1442,875),f"{elapsed//60:02d}:{elapsed%60:02d}",18,INK,"mono","rm")
    return f.image



def export_video(timeline, audio, chapters, target):
    cmd = [
        "ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-n",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "pipe:0",
        "-i", str(audio), "-f", "ffmetadata", "-i", str(chapters),
        "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "2", "-map_chapters", "2",
        "-vf", "scale=1920:1080:flags=bicubic,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-profile:v", "high", "-level", "4.1",
        "-c:a", "aac", "-ar", "48000", "-b:a", "128k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=8",
        "-movflags", "+faststart", "-metadata:s:a:0", "language=vie",
        "-metadata:s:v:0", "language=vie", str(target),
    ]
    with Popen(cmd, stdin=PIPE) as process:
        for scene in timeline:
            print(f"Đang dựng {scene['scene']}", flush=True)
            base = chrome(scene["scene"], scene["start"])
            for frame in range(scene["start"] * FPS, scene["end"] * FPS):
                process.stdin.write(render(base, scene, frame / FPS).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg không xuất được video.")
