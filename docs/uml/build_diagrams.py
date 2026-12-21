"""生成 BookNest 实验报告用的三张 UML 图（SVG 源文件）。

运行：python docs/uml/build_diagrams.py
作者：王家浩　学号：2024214372
设计依据：docs/superpowers/specs/2026-12-21-booknest-design.md 与实际领域服务。
PNG 由 Edge 无头浏览器把 SVG 栅格化（见 scripts/render_uml.cjs 或构建记录）。
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
FONT = "'Microsoft YaHei','Segoe UI',sans-serif"
SERIF = "'Noto Serif SC','SimSun','Microsoft YaHei',serif"


def header(width: int, title: str, kind: str, accent: str) -> str:
    return f"""
  <rect x="0" y="0" width="{width}" height="112" fill="#f7f2e8"/>
  <rect x="0" y="0" width="{width}" height="6" fill="#153d35"/>
  <rect x="54" y="29" width="6" height="57" rx="3" fill="{accent}"/>
  <text x="78" y="60" font-family="{SERIF}" font-size="35" font-weight="700" fill="#173b35">{escape(title)}</text>
  <text x="79" y="90" font-family="{FONT}" font-size="17.5" fill="#61746a">{escape(kind)}　｜　作者：王家浩　学号：2024214372　｜　2026-12-21</text>
  <g transform="translate({width - 354},35)">
    <rect x="0" y="0" width="300" height="44" rx="22" fill="#173b35"/>
    <circle cx="23" cy="22" r="5" fill="#f4bb78"/>
    <text x="38" y="28" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#fff7e7">BookNest · 实验2 DevCloud</text>
  </g>
  <line x1="0" y1="112" x2="{width}" y2="112" stroke="#e5dac8" stroke-width="1.5"/>
"""


# =====================================================================
# 1. 用例图
# =====================================================================
def build_use_case() -> str:
    parts: list[str] = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1175" viewBox="0 0 1600 1175">
  <defs>
    <filter id="soft" x="-20%" y="-30%" width="140%" height="170%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#1a3d35" flood-opacity="0.10"/>
    </filter>
    <marker id="incArrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="12" markerHeight="12" orient="auto" markerUnits="userSpaceOnUse">
      <path d="M1 1 L10 6 L1 11" fill="none" stroke="#6c5b93" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
    <marker id="extArrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="12" markerHeight="12" orient="auto" markerUnits="userSpaceOnUse">
      <path d="M1 1 L10 6 L1 11" fill="none" stroke="#427e99" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.8" fill="#cfdcd4" opacity="0.55"/>
    </pattern>
  </defs>
  <rect width="1600" height="1175" fill="#fffefb"/>
  {header(1600, "BookNest 图书借阅管理系统", "UML 用例图（Use Case Diagram）", "#e8875a")}
  <rect x="230" y="128" width="1320" height="958" rx="26" fill="url(#dots)" stroke="#2c6658" stroke-width="2.6"/>
  <rect x="230" y="128" width="1320" height="958" rx="26" fill="none" stroke="#2c6658" stroke-width="2.6"/>
  <rect x="770" y="143" width="240" height="34" rx="17" fill="#fffefb" stroke="#9bbcb1"/>
  <text x="890" y="166" text-anchor="middle" font-family="{FONT}" font-size="16.5" font-weight="600" fill="#286354">系统边界 · BookNest</text>
''')

    # ---- actors -----------------------------------------------------
    def actor(x: int, y: int, name: str, en: str, color: str) -> str:
        return f'''<g>
      <circle cx="{x}" cy="{y - 58}" r="24" fill="#fffaf0" stroke="none" opacity=".7"/>
      <circle cx="{x}" cy="{y - 58}" r="16" fill="#fffdf8" stroke="{color}" stroke-width="2.5"/>
      <line x1="{x}" y1="{y - 42}" x2="{x}" y2="{y + 8}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="{x - 26}" y1="{y - 26}" x2="{x + 26}" y2="{y - 26}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="{x}" y1="{y + 8}" x2="{x - 20}" y2="{y + 40}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="{x}" y1="{y + 8}" x2="{x + 20}" y2="{y + 40}" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
      <text x="{x}" y="{y + 71}" text-anchor="middle" font-family="{FONT}" font-size="21" font-weight="700" fill="#203f36">{escape(name)}</text>
      <text x="{x}" y="{y + 93}" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="#8b958d" letter-spacing="1">{escape(en)}</text>
    </g>'''

    # ---- use-case geometry / drawing --------------------------------
    primary = {
        "UC-01": ("注册读者账户", 185, "#fff6e1", "#d7a04b", "#5d4c1e"),
        "UC-02": ("登录系统", 256, "#fff6e1", "#d7a04b", "#5d4c1e"),
        "UC-03": ("检索与筛选馆藏", 346, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-04": ("收藏 / 取消收藏", 414, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-05": ("借阅图书", 482, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-06": ("续借图书", 550, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-07": ("归还图书", 618, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-08": ("查看我的借阅", 686, "#e9f5f0", "#3a8874", "#1f4f42"),
        "UC-09": ("维护馆藏图书", 790, "#fff0e5", "#d58058", "#7e4225"),
        "UC-10": ("查看馆藏运营统计", 858, "#fff0e5", "#d58058", "#7e4225"),
        "UC-11": ("查看全部借阅记录", 926, "#fff0e5", "#d58058", "#7e4225"),
    }
    included = {
        "UC-12": ("校验库存与借阅资格", 482, 164),
        "UC-13": ("校验续借资格", 550, 152),
        "UC-14": ("回补可借库存", 618, 152),
    }
    CX = 430

    # Associations first, behind use cases.
    parts.append('  <g fill="none" stroke="#334e46" stroke-width="1.8" stroke-linecap="round">')
    for uid in ("UC-01", "UC-02"):
        _, y, *_ = primary[uid]
        parts.append(f'    <line x1="143" y1="205" x2="{CX - 154}" y2="{y}"/>')
    for uid in ("UC-03", "UC-04", "UC-05", "UC-06", "UC-07", "UC-08"):
        _, y, *_ = primary[uid]
        parts.append(f'    <line x1="143" y1="474" x2="{CX - 154}" y2="{y}"/>')
    for uid in ("UC-09", "UC-10", "UC-11"):
        _, y, *_ = primary[uid]
        parts.append(f'    <line x1="143" y1="824" x2="{CX - 154}" y2="{y}"/>')
    parts.append('  </g>')

    # Actor generalization: Administrator inherits all Reader behaviour.
    parts.append('''  <g stroke="#334e46" stroke-width="1.8" fill="none">
    <path d="M90 824 H48 Q38 824 38 814 V531 Q38 521 48 521 H89"/>
  </g>
  <polygon points="107,521 89,510 89,532" fill="#fffefb" stroke="#334e46" stroke-width="1.8"/>
  <text x="27" y="676" text-anchor="middle" transform="rotate(-90 27 676)" font-family="''' + FONT + '''" font-size="14.5" fill="#72847a">泛化：管理员继承读者的全部能力</text>
''')

    for uid, (label, y, fill, stroke, color) in primary.items():
        parts.append(f'''  <g filter="url(#soft)">
    <ellipse cx="{CX}" cy="{y}" rx="154" ry="35" fill="{fill}" stroke="{stroke}" stroke-width="2.3"/>
    <text x="{CX}" y="{y + 1}" text-anchor="middle" dominant-baseline="middle" font-family="{FONT}" font-size="18.5" font-weight="600" fill="{color}"><tspan font-size="12.5" font-weight="700" opacity=".63">{uid}</tspan><tspan dx="7">{escape(label)}</tspan></text>
  </g>''')

    IRX = 1080
    for uid, (label, y, rx) in included.items():
        parts.append(f'''  <g filter="url(#soft)">
    <ellipse cx="{IRX}" cy="{y}" rx="{rx}" ry="35" fill="#f1ecfa" stroke="#7663a1" stroke-width="2.3"/>
    <text x="{IRX}" y="{y + 1}" text-anchor="middle" dominant-baseline="middle" font-family="{FONT}" font-size="18" font-weight="600" fill="#4d3d73"><tspan font-size="12.5" font-weight="700" opacity=".62">{uid}</tspan><tspan dx="6">{escape(label)}</tspan></text>
  </g>''')

    # include arrows
    for base_y, target_left, label_y in ((482, 916, 464), (550, 928, 532), (618, 928, 600)):
        parts.append(f'''  <line x1="{CX + 156}" y1="{base_y}" x2="{target_left}" y2="{base_y}" stroke="#6c5b93" stroke-width="2.1" stroke-dasharray="8 6" marker-end="url(#incArrow)"/>
  <text x="748" y="{label_y}" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="17.5" font-weight="600" fill="#65538c">«include»</text>''')

    # optional extension: filter/search loans extends viewing my loans
    parts.append(f'''  <g filter="url(#soft)">
    <ellipse cx="790" cy="780" rx="185" ry="37" fill="#eaf4fb" stroke="#4b8da9" stroke-width="2.3"/>
    <text x="790" y="781" text-anchor="middle" dominant-baseline="middle" font-family="{FONT}" font-size="18" font-weight="600" fill="#25546b"><tspan font-size="12.5" font-weight="700" opacity=".62">UC-15</tspan><tspan dx="6">按关键词或状态筛选借阅记录</tspan></text>
  </g>
  <path d="M611 771 L578 698" fill="none" stroke="#427e99" stroke-width="2.1" stroke-dasharray="8 6" marker-end="url(#extArrow)"/>
  <rect x="581" y="704" width="93" height="26" rx="8" fill="#fffefb"/>
  <text x="627" y="723" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="17" font-weight="600" fill="#367796">«extend»</text>
  <text x="790" y="843" text-anchor="middle" font-family="{FONT}" font-size="15.5" fill="#517686">{{已输入关键词或选择状态}}</text>
''')

    parts.append(actor(115, 239, "未登录访客", "VISITOR", "#876836"))
    parts.append(actor(115, 500, "读者", "READER", "#225d50"))
    parts.append(actor(115, 850, "管理员", "ADMINISTRATOR", "#a55a37"))

    parts.append(f'''  <rect x="0" y="1110" width="1600" height="65" fill="#fbf8f0"/>
  <g font-family="{FONT}" font-size="15.5" fill="#596c63">
    <line x1="60" y1="1143" x2="112" y2="1143" stroke="#334e46" stroke-width="2"/><text x="124" y="1148">参与者关联</text>
    <line x1="275" y1="1143" x2="333" y2="1143" stroke="#6c5b93" stroke-width="2" stroke-dasharray="8 6"/><polygon points="333,1137 342,1143 333,1149" fill="none" stroke="#6c5b93" stroke-width="1.6"/><text x="352" y="1148">«include» 包含（必然发生）</text>
    <line x1="660" y1="1143" x2="718" y2="1143" stroke="#427e99" stroke-width="2" stroke-dasharray="8 6"/><polygon points="718,1137 727,1143 718,1149" fill="none" stroke="#427e99" stroke-width="1.6"/><text x="737" y="1148">«extend» 扩展（条件触发）</text>
    <polygon points="1034,1143 1017,1134 1017,1152" fill="#fffefb" stroke="#334e46" stroke-width="1.6"/><line x1="1017" y1="1143" x2="980" y2="1143" stroke="#334e46" stroke-width="1.8"/><text x="1048" y="1148">泛化（空心三角指向父参与者）</text>
    <text x="1540" y="1148" text-anchor="end" fill="#9a9c90">共 3 个参与者 · 15 个用例</text>
  </g>
</svg>''')
    return "\n".join(parts)


# =====================================================================
# 2. 类图
# =====================================================================
def class_box(x, y, w, title, stereotype, attrs, methods, fill, stroke, dashed=False, italic=False):
    hdr = 64 if stereotype else 50
    h = hdr
    if attrs:
        h += 8 + len(attrs) * 23 + 8
    if methods:
        h += 8 + len(methods) * 23 + 10
    dash = ' stroke-dasharray="9 6"' if dashed else ""
    italic_style = ' font-style="italic"' if italic else ""
    out = [f'<g filter="url(#soft)">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fffdf8" stroke="{stroke}" stroke-width="2.1"{dash}/>',
           f'<path d="M{x + 14} {y} H{x + w - 14} Q{x + w} {y} {x + w} {y + 14} V{y + hdr} H{x} V{y + 14} Q{x} {y} {x + 14} {y} Z" fill="{fill}" stroke="none"/>',
           f'<line x1="{x}" y1="{y + hdr}" x2="{x + w}" y2="{y + hdr}" stroke="{stroke}" stroke-width="1.6"/>']
    if stereotype:
        out.append(f'<text x="{x + 19}" y="{y + 21}" font-family="{FONT}" font-size="12" font-weight="700" letter-spacing="1.3" fill="{stroke}">«{escape(stereotype)}»</text>')
        out.append(f'<text x="{x + 19}" y="{y + 49}" font-family="{FONT}" font-size="23" font-weight="700" fill="#233c35"{italic_style}>{escape(title)}</text>')
    else:
        out.append(f'<text x="{x + 19}" y="{y + 34}" font-family="{FONT}" font-size="24" font-weight="700" fill="#233c35"{italic_style}>{escape(title)}</text>')
    cursor = y + hdr
    if attrs:
        for i, row in enumerate(attrs):
            out.append(f'<text x="{x + 20}" y="{cursor + 24 + i * 23}" font-family="Consolas,{FONT}" font-size="17.2" fill="#2c443c">{escape(row)}</text>')
        cursor += 8 + len(attrs) * 23 + 8
        if methods:
            out.append(f'<line x1="{x}" y1="{cursor}" x2="{x + w}" y2="{cursor}" stroke="{stroke}" stroke-width="1.2" opacity=".6"/>')
    if methods:
        start = cursor + 22 if attrs else y + hdr + 28
        for i, row in enumerate(methods):
            out.append(f'<text x="{x + 20}" y="{start + i * 23}" font-family="Consolas,{FONT}" font-size="17.2" fill="#2c443c">{escape(row)}</text>')
    out.append('</g>')
    return "\n".join(out), h


def build_class() -> str:
    P = []
    P.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1360" viewBox="0 0 1800 1360">
  <defs>
    <filter id="soft" x="-20%" y="-25%" width="140%" height="170%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#173d35" flood-opacity=".10"/></filter>
    <marker id="gen" viewBox="0 0 18 18" refX="16" refY="9" markerWidth="18" markerHeight="18" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1 1 L16 9 L1 17 Z" fill="#fffdf8" stroke="#344e45" stroke-width="1.7"/></marker>
    <marker id="dep" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="12" markerHeight="12" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L10 6 L1 11" fill="none" stroke="#7a6b59" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>
    <pattern id="dots2" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".8" fill="#d8d5c9" opacity=".5"/></pattern>
  </defs>
  <rect width="1800" height="1360" fill="#fffefb"/>
  {header(1800, "BookNest 图书借阅管理系统", "UML 类图（Class Diagram）· 领域模型", "#4d8d7e")}
  <rect x="42" y="130" width="1716" height="1148" rx="26" fill="url(#dots2)" opacity=".55"/>
''')

    # ---- boxes ------------------------------------------------------
    account, account_h = class_box(110, 148, 430, "Account", "abstract", [
        "- id: int", "- studentId: str", "- name: str", "- passwordHash: str", "- role: Role"
    ], ["+ checkPassword(raw): bool", "+ hasRole(role): bool"], "#d9eee6", "#2d6b5c", italic=True)
    reader, reader_h = class_box(75, 490, 450, "Reader", "", [], [
        "+ borrow(bookId): Loan", "+ renew(loanId): Loan", "+ returnBook(loanId): Loan", "+ toggleFavorite(bookId): bool", "+ getMyLoans(): List<Loan>"
    ], "#e9f5ef", "#2f7a68")
    admin, admin_h = class_box(75, 752, 470, "Administrator", "", [], [
        "+ addBook(data): Book", "+ updateBook(id, data): Book", "+ archiveBook(id): void", "+ restoreBook(id): void", "+ getDashboard(): Stats"
    ], "#fff0e4", "#c7774d")
    category, cat_h = class_box(1350, 140, 350, "Category", "", [
        "- id: int", "- name: str", "- description: str"
    ], ["+ bookCount(): int"], "#e8eef7", "#5c769b")
    book, book_h = class_box(1310, 390, 430, "Book", "", [
        "- id: int", "- isbn: str", "- title: str", "- author: str", "- publisher: str", "- publishYear: int", "- totalCopies: int", "- availableCopies: int", "- isArchived: bool"
    ], ["+ isAvailable(): bool", "+ changeCopies(delta): void"], "#fff4d9", "#b28b41")
    favorite, fav_h = class_box(720, 136, 420, "Favorite", "association class", [
        "- userId: int {FK}", "- bookId: int {FK}", "- createdAt: datetime"
    ], [], "#e6f3f7", "#4f899d")
    loan, loan_h = class_box(820, 880, 480, "Loan", "", [
        "- id: int", "- borrowedAt: datetime", "- dueAt: datetime", "- returnedAt: datetime | null", "- renewedCount: int", "- status: active | returned"
    ], ["+ currentState(now): LoanState", "+ canRenew(now): bool", "+ renew(): void", "+ markReturned(now): void"], "#f1eafb", "#76619d")
    service, svc_h = class_box(1360, 900, 400, "LibraryService", "service", [], [
        "+ borrowBook(userId, bookId): Loan", "+ renewLoan(loanId, userId): Loan", "+ returnLoan(loanId, actor): Loan", "+ addBook(data, actor): Book"
    ], "#eceee8", "#63746a", dashed=True)
    # computed heights from helper are useful for route coordinates
    acc_bottom = 148 + account_h
    reader_bottom = 490 + reader_h
    book_bottom = 390 + book_h
    print("class box heights:", {"Account": account_h, "Reader": reader_h, "Admin": admin_h, "Category": cat_h, "Book": book_h, "Favorite": fav_h, "Loan": loan_h, "Service": svc_h})

    # ---- relationships (drawn under boxes for clean joins) ----------
    P.append('  <!-- inheritance -->')
    P.append(f'  <line x1="300" y1="{490 - 1}" x2="300" y2="{acc_bottom + 2}" stroke="#344e45" stroke-width="2.2" marker-end="url(#gen)"/>')
    P.append(f'  <line x1="310" y1="{752 - 1}" x2="300" y2="{reader_bottom + 2}" stroke="#344e45" stroke-width="2.2" marker-end="url(#gen)"/>')
    P.append('  <!-- Category 1 : 0..* Book -->')
    P.append(f'  <line x1="1525" y1="{140 + cat_h}" x2="1525" y2="390" stroke="#3d5b50" stroke-width="2.2"/>')
    P.append('  <rect x="1539" y="308" width="80" height="29" rx="8" fill="#fffefb"/><text x="1548" y="329" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">1</text>')
    P.append('  <text x="1539" y="378" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">0..*</text>')
    P.append('  <rect x="1542" y="335" width="72" height="27" rx="8" fill="#fffefb"/><text x="1577" y="354" text-anchor="middle" font-family="'+FONT+'" font-size="16" fill="#6a786f">包含</text>')

    P.append('  <!-- Reader * : * Book via Favorite association class -->')
    P.append('  <line x1="525" y1="545" x2="1310" y2="545" stroke="#3d6f83" stroke-width="2.4"/>')
    P.append('  <rect x="532" y="520" width="36" height="27" rx="7" fill="#fffefb"/><text x="542" y="542" font-family="Consolas,monospace" font-size="20" font-weight="700" fill="#316981">*</text>')
    P.append('  <rect x="1275" y="520" width="32" height="27" rx="7" fill="#fffefb"/><text x="1282" y="542" font-family="Consolas,monospace" font-size="20" font-weight="700" fill="#316981">*</text>')
    P.append('  <rect x="772" y="519" width="152" height="29" rx="10" fill="#eff9fb" stroke="#b8d7e0" stroke-width="1"/><text x="848" y="540" text-anchor="middle" font-family="'+FONT+'" font-size="16" font-weight="600" fill="#32667a">收藏（多对多）</text>')
    P.append(f'  <line x1="930" y1="{136 + fav_h}" x2="930" y2="545" stroke="#4f899d" stroke-width="2" stroke-dasharray="7 6"/>')
    P.append('  <circle cx="930" cy="545" r="4.5" fill="#fffefb" stroke="#4f899d" stroke-width="2"/>')

    P.append('  <!-- Reader 1 : 0..* Loan -->')
    P.append('  <line x1="430" y1="673" x2="920" y2="880" stroke="#3d5b50" stroke-width="2.2"/>')
    P.append('  <rect x="437" y="678" width="28" height="28" rx="8" fill="#fffefb"/><text x="444" y="700" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">1</text>')
    P.append('  <rect x="886" y="842" width="68" height="28" rx="8" fill="#fffefb"/><text x="893" y="864" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">0..*</text>')
    P.append('  <rect x="627" y="744" width="116" height="30" rx="10" fill="#fffefb" stroke="#d8cfc0"/><text x="685" y="766" text-anchor="middle" font-family="'+FONT+'" font-size="16.5" font-weight="600" fill="#4b6157">发起借阅</text>')

    P.append('  <!-- Book 1 : 0..* Loan -->')
    P.append('  <line x1="1400" y1="727" x2="1190" y2="880" stroke="#3d5b50" stroke-width="2.2"/>')
    P.append('  <rect x="1407" y="733" width="28" height="28" rx="8" fill="#fffefb"/><text x="1414" y="755" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">1</text>')
    P.append('  <rect x="1172" y="839" width="68" height="28" rx="8" fill="#fffefb"/><text x="1179" y="861" font-family="Consolas,monospace" font-size="18" font-weight="700" fill="#2e6053">0..*</text>')
    P.append('  <rect x="1259" y="761" width="115" height="30" rx="10" fill="#fffefb" stroke="#d8cfc0"/><text x="1316" y="783" text-anchor="middle" font-family="'+FONT+'" font-size="16.5" font-weight="600" fill="#4b6157">被借阅</text>')

    P.append('  <!-- service dependency -->')
    P.append('  <line x1="1360" y1="978" x2="1305" y2="978" stroke="#7a6b59" stroke-width="2.2" stroke-dasharray="8 6" marker-end="url(#dep)"/>')
    P.append('  <text x="1333" y="959" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="15.5" font-weight="600" fill="#756552">«use»</text>')

    for block in (account, reader, admin, category, book, favorite, loan, service):
        P.append(block)

    # A concise mapping note; helps reader connect UML to SQLite tables.
    P.append(f'''  <rect x="76" y="978" width="640" height="250" rx="18" fill="#fbf8f0" stroke="#e2d8c6" stroke-width="1.5"/>
  <text x="102" y="1015" font-family="{FONT}" font-size="18" font-weight="700" fill="#28483e">模型说明</text>
  <text x="102" y="1048" font-family="{FONT}" font-size="16.5" fill="#526a60">• Account 抽象账户；Reader 继承 Account，Administrator 继承 Reader 并扩展管理职责。</text>
  <text x="102" y="1079" font-family="{FONT}" font-size="16.5" fill="#526a60">• Category 1 : 0..* Book；Reader 与 Book 通过 Favorite 形成 * : * 收藏关系。</text>
  <text x="102" y="1110" font-family="{FONT}" font-size="16.5" fill="#526a60">• Loan 是借阅关联实体：Reader 1 : 0..* Loan，Book 1 : 0..* Loan。</text>
  <text x="102" y="1141" font-family="{FONT}" font-size="16.5" fill="#526a60">• 关键规则：借期 30 天；最多续借 1 次、每次 +15 天；逾期或已归还不可续借。</text>
  <text x="102" y="1172" font-family="{FONT}" font-size="16.5" fill="#526a60">• 持久化映射：users 单表 + role；favorites(userId, bookId) 联合主键。</text>
  <text x="102" y="1203" font-family="{FONT}" font-size="16.5" fill="#526a60">• 业务方法按领域概念示意；事务编排与权限校验集中在 LibraryService。</text>

  <rect x="0" y="1290" width="1800" height="70" fill="#fbf8f0"/>
  <g font-family="{FONT}" font-size="15.5" fill="#596c63">
    <line x1="58" y1="1325" x2="112" y2="1325" stroke="#344e45" stroke-width="2.2"/><text x="124" y="1330">关联（多重性）</text>
    <line x1="285" y1="1325" x2="345" y2="1325" stroke="#344e45" stroke-width="2.2"/><polygon points="345,1325 328,1316 328,1334" fill="#fffefb" stroke="#344e45" stroke-width="1.6"/><text x="358" y="1330">泛化 / 继承</text>
    <line x1="510" y1="1325" x2="570" y2="1325" stroke="#4f899d" stroke-width="2" stroke-dasharray="7 6"/><text x="582" y="1330">关联类 / 依赖</text>
    <text x="1740" y="1330" text-anchor="end" fill="#9a9c90">共 7 个领域类 + 1 个应用服务类</text>
  </g>
</svg>''')
    return "\n".join(P)


# =====================================================================
# 3. 状态图：借阅记录 Loan 的状态机
# =====================================================================
def build_state() -> str:
    W, H = 1900, 1284
    parts: list[str] = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <filter id="soft" x="-20%" y="-25%" width="140%" height="170%"><feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#1b3a32" flood-opacity=".11"/></filter>
    <marker id="flow" viewBox="0 0 14 14" refX="11.5" refY="7" markerWidth="14" markerHeight="14" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1.2 L12 7 L1 12.8" fill="none" stroke="#314b43" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker>
  </defs>
  <rect width="{W}" height="{H}" fill="#fffefb"/>
  {header(W, "BookNest 借阅状态机", "UML 状态图（State Machine Diagram）· 关键对象：Loan 借阅记录", "#8a6eb5")}
''')

    def state_box(x, y, w, h, title, en, subtitle, fill, stroke, title_color):
        return f'''  <g filter="url(#soft)">
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{fill}" stroke="{stroke}" stroke-width="2.6"/>
    <circle cx="{x + 31}" cy="{y + 43}" r="7" fill="{stroke}"/>
    <text x="{x + 50}" y="{y + 54}" font-family="{SERIF}" font-size="31" font-weight="700" fill="{title_color}">{escape(title)}</text>
    <text x="{x + w - 24}" y="{y + 49}" text-anchor="end" font-family="{FONT}" font-size="13.5" font-weight="700" letter-spacing="1.8" fill="{stroke}" opacity=".72">{escape(en.upper())}</text>
    <line x1="{x + 28}" y1="{y + 76}" x2="{x + w - 26}" y2="{y + 76}" stroke="{stroke}" stroke-width="1.1" opacity=".35"/>
    <text x="{x + 29}" y="{y + 108}" font-family="Consolas,{FONT}" font-size="15.5" fill="{title_color}" opacity=".86">{escape(subtitle)}</text>
  </g>'''

    def pill(cx, cy, width, text, fill, stroke, color):
        return f'''  <g filter="url(#soft)">
    <rect x="{cx - width / 2}" y="{cy - 15}" width="{width}" height="30" rx="15" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
    <text x="{cx}" y="{cy + 1}" text-anchor="middle" dominant-baseline="middle" font-family="{FONT}" font-size="16.2" font-weight="700" fill="{color}">{escape(text)}</text>
  </g>'''

    # State boxes first (arrows go behind boxes).
    parts.append(state_box(390, 450, 350, 140, "借阅中", "Borrowed", "now ≤ dueAt ∧ renewedCount = 0", "#e8f5ef", "#2c806d", "#1c594b"))
    parts.append(state_box(980, 200, 350, 140, "已续借", "Renewed", "now ≤ dueAt ∧ renewedCount = 1", "#fff4d4", "#b18528", "#755714"))
    parts.append(state_box(980, 700, 350, 140, "已逾期", "Overdue", "now > dueAt ∧ status = active", "#fde8e3", "#c35e50", "#8b3f34"))
    parts.append(state_box(1495, 450, 310, 140, "已归还", "Returned", "status = returned ∧ returnedAt ≠ null", "#e8f0f7", "#55819d", "#2f607d"))

    # Initial and final pseudo states.
    parts.append('  <g><circle cx="135" cy="520" r="22" fill="#243a34"/><text x="135" y="488" text-anchor="middle" font-family="Consolas,monospace" font-size="13" font-weight="700" fill="#778b80">start</text></g>')
    parts.append('  <g><circle cx="1860" cy="520" r="19" fill="#fffefb" stroke="#243a34" stroke-width="2.6"/><circle cx="1860" cy="520" r="11" fill="#243a34"/><text x="1860" y="488" text-anchor="middle" font-family="Consolas,monospace" font-size="13" font-weight="700" fill="#778b80">final</text></g>')

    parts.append('  <g fill="none" stroke="#314b43" stroke-width="2.45" stroke-linecap="round" stroke-linejoin="round">')
    # ① create: initial -> Borrowed
    parts.append('    <line x1="158" y1="520" x2="384" y2="520" marker-end="url(#flow)"/>')
    # ② renew: Borrowed -> Renewed
    parts.append('    <path d="M700 450 C710 350 820 303 978 298" marker-end="url(#flow)"/>')
    # ③ Borrowed -> Overdue (time event)
    parts.append('    <path d="M630 592 C700 652 810 720 978 747" marker-end="url(#flow)"/>')
    # ④ Borrowed -> Returned
    parts.append('    <line x1="742" y1="520" x2="1490" y2="520" marker-end="url(#flow)"/>')
    # ⑤ Renewed -> Overdue (time event), routed in the right corridor
    parts.append('    <path d="M1332 275 C1388 275 1420 305 1420 355 L1420 640 C1420 690 1360 700 1260 702" marker-end="url(#flow)"/>')
    # ⑥ Renewed -> Returned
    parts.append('    <line x1="1332" y1="305" x2="1568" y2="447" marker-end="url(#flow)"/>')
    # ⑦ Overdue -> Returned
    parts.append('    <path d="M1332 785 C1400 785 1450 730 1500 655 C1540 604 1595 590 1636 590" marker-end="url(#flow)"/>')
    # final
    parts.append('    <line x1="1808" y1="520" x2="1840" y2="520" marker-end="url(#flow)"/>')
    parts.append('  </g>')

    # Short numbered tags directly on the transitions; full event/guard/action table below.
    parts.append(pill(250, 556, 132, "① 借书成功", "#fff3df", "#e2b878", "#7e5424"))
    parts.append(pill(860, 383, 132, "② 续借成功", "#fff6db", "#d6b45c", "#795b1f"))
    parts.append(pill(760, 642, 218, "③ 到期未还 · 时间事件", "#fff0e8", "#e0b09a", "#8a4730"))
    parts.append(pill(1110, 493, 132, "④ 归还图书", "#eaf6fb", "#91c1d2", "#27657d"))
    parts.append(pill(1640, 326, 218, "⑤ 到期未还 · 时间事件", "#fff6db", "#d6b45c", "#795b1f"))
    parts.append(pill(1512, 360, 132, "⑥ 归还图书", "#eaf6fb", "#91c1d2", "#27657d"))
    parts.append(pill(1618, 674, 148, "⑦ 逾期归还", "#fdeeea", "#e0a69e", "#914238"))
    parts.append('<text x="1861" y="472" text-anchor="middle" font-family="'+FONT+'" font-size="14.5" font-weight="600" fill="#547469">借阅完成</text>')

    # Transition table: event + guard + action for each arrow.
    rows = [
        ("①", "初始 → 借阅中", "借书成功 [未下架 ∧ 库存>0 ∧ 无在借重复 ∧ 在借数<5]", "/ 写入Loan，availableCopies−1，dueAt = borrowedAt + 30天"),
        ("②", "借阅中 → 已续借", "续借成功 [now ≤ dueAt ∧ renewedCount = 0]", "/ renewedCount+1，dueAt ← dueAt + 15天"),
        ("③", "借阅中 → 已逾期", "时间事件 [now > dueAt（到期未还）]", "/ 派生状态 = 已逾期，禁止续借，只能归还"),
        ("④", "借阅中 → 已归还", "归还图书 [借阅有效 ∧ 状态为借阅中]", "/ returnedAt=now，status=returned，可借库存+1"),
        ("⑤", "已续借 → 已逾期", "时间事件 [now > dueAt（到期未还）]", "/ 派生状态 = 已逾期，续借通道关闭，只能归还"),
        ("⑥", "已续借 → 已归还", "归还图书 [借阅有效 ∧ 状态为已续借]", "/ returnedAt=now，status=returned，可借库存+1"),
        ("⑦", "已逾期 → 已归还", "归还图书 [状态为已逾期 ∧ 收到归还请求]", "/ returnedAt=now，status=returned，可借库存+1"),
    ]
    parts.append(f'''  <defs><clipPath id="tableClip"><rect x="80" y="884" width="1740" height="252" rx="16"/></clipPath></defs>
  <rect x="80" y="884" width="1740" height="252" rx="16" fill="#fffdf8" stroke="#d8d0c1" stroke-width="1.5"/>
  <g clip-path="url(#tableClip)">
    <rect x="80" y="884" width="1740" height="34" fill="#173b35"/>
    <rect x="80" y="918" width="1740" height="25" fill="#f5f8f4"/>
    <rect x="80" y="968" width="1740" height="25" fill="#f5f8f4"/>
    <rect x="80" y="1018" width="1740" height="25" fill="#f5f8f4"/>
    <rect x="80" y="1068" width="1740" height="25" fill="#f5f8f4"/>
''')
    parts.append(f'''    <text x="102" y="907" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#fff6e5">编号</text>
    <text x="158" y="907" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#fff6e5">状态迁移</text>
    <text x="404" y="907" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#fff6e5">触发事件 [守卫条件]</text>
    <text x="1022" y="907" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#fff6e5">动作 / 结果</text>
''')
    for i, (num, edge, event_guard, action) in enumerate(rows):
        base = 942 + i * 25
        parts.append(f'''    <text x="102" y="{base}" font-family="{FONT}" font-size="16.3" font-weight="700" fill="#9a522f">{num}</text>
    <text x="158" y="{base}" font-family="{FONT}" font-size="15.3" font-weight="600" fill="#294d42">{escape(edge)}</text>
    <text x="404" y="{base}" font-family="{FONT}" font-size="15.3" fill="#405850">{escape(event_guard)}</text>
    <text x="1022" y="{base}" font-family="{FONT}" font-size="15.3" fill="#405850">{escape(action)}</text>
''')
    parts.append('  </g>\n')
    parts.append(f'''  <text x="86" y="1165" font-family="{FONT}" font-size="15.6" fill="#526a60">• 时间事件：now 严格大于 dueAt 时进入「已逾期」；now = dueAt 仍为未逾期。续借只改变 dueAt，不改变已借出时间。</text>
  <text x="86" y="1193" font-family="{FONT}" font-size="15.6" fill="#526a60">• 守卫不满足时请求不迁移并返回 409（如逾期续借、再次续借、重复归还）；「已逾期 / 已续借」由 loan_state(loan, now) 派生，数据库 status 仅存 active / returned。</text>
''')

    parts.append(f'''  <rect x="0" y="1210" width="{W}" height="74" fill="#fbf8f0"/>
  <g font-family="{FONT}" font-size="15.5" fill="#596c63">
    <circle cx="65" cy="1247" r="9" fill="#243a34"/><text x="84" y="1252">初始状态</text>
    <circle cx="217" cy="1247" r="9" fill="none" stroke="#243a34" stroke-width="2.2"/><circle cx="217" cy="1247" r="4.5" fill="#243a34"/><text x="236" y="1252">终止状态</text>
    <line x1="377" y1="1247" x2="435" y2="1247" stroke="#314b43" stroke-width="2.3"/><polygon points="435,1240 446,1247 435,1254" fill="none" stroke="#314b43" stroke-width="1.6"/><text x="458" y="1252">事件 [守卫条件] / 动作（编号与表中迁移对应）</text>
    <text x="1840" y="1252" text-anchor="end" fill="#9a9c90">4 个命名状态 · 7 条状态迁移 + 终止 · 对象：Loan</text>
  </g>
</svg>''')
    return "\n".join(parts)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "use-case.svg").write_text(build_use_case(), encoding="utf-8")
    (OUT / "class-diagram.svg").write_text(build_class(), encoding="utf-8")
    (OUT / "state-diagram.svg").write_text(build_state(), encoding="utf-8")
    print("Wrote", OUT / "use-case.svg")
    print("Wrote", OUT / "class-diagram.svg")
    print("Wrote", OUT / "state-diagram.svg")
