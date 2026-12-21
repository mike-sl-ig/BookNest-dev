"""课程演示种子数据。作者：王家浩　学号：2024214372。

种子密码仅用于课程验收；真实项目应在首次启动时替换管理员口令。
"""
from __future__ import annotations

import sqlite3

from .domain import to_iso, utcnow
from .security import hash_password

CATEGORIES = [
    ("文学", "小说、散文与经典文学"),
    ("历史", "历史叙事与文明观察"),
    ("计算机", "编程、算法与系统基础"),
    ("科学", "自然科学与科普阅读"),
    ("经济管理", "经济思想与组织管理"),
    ("哲学", "哲学经典与思辨传统"),
]

BOOKS = [
    ("9787506365437", "活着", "余华", "文学", "作家出版社", 2012, 4, "jade", "以普通人的一生，写尽时代变迁中的坚韧与温情。"),
    ("9787530216781", "平凡的世界", "路遥", "文学", "北京十月文艺出版社", 2017, 3, "amber", "在平凡的生活里，看见不平凡的奋斗与尊严。"),
    ("9787544253994", "百年孤独", "加西亚·马尔克斯", "文学", "南海出版公司", 2011, 2, "plum", "布恩迪亚家族七代人的传奇，魔幻现实主义的丰碑。"),
    ("9787536692930", "三体", "刘慈欣", "文学", "重庆出版社", 2008, 3, "coral", "从一次神秘的科学危机出发，展开恢弘的宇宙想象。"),
    ("9787508647357", "人类简史", "尤瓦尔·赫拉利", "历史", "中信出版社", 2014, 3, "sand", "从认知革命到科学革命，重新审视人类共同的历程。"),
    ("9787101003390", "万历十五年", "黄仁宇", "历史", "中华书局", 1982, 2, "moss", "以一年为切片，观察晚明制度与人物命运的深层结构。"),
    ("9787208131478", "乡土中国", "费孝通", "历史", "北京大学出版社", 2012, 2, "clay", "理解中国基层社会的经典之作，讲述熟悉又陌生的乡土逻辑。"),
    ("9787111407010", "算法导论（原书第3版）", "托马斯·科尔曼", "计算机", "机械工业出版社", 2013, 2, "indigo", "系统讲解算法设计与分析，计算机科学的经典教材。"),
    ("9787111544937", "深入理解计算机系统（原书第3版）", "兰德尔·布莱恩特", "计算机", "机械工业出版社", 2016, 2, "slate", "从程序员的视角贯通代码、处理器、存储器与操作系统。"),
    ("9787115216878", "代码整洁之道", "罗伯特·C·马丁", "计算机", "人民邮电出版社", 2010, 1, "rust", "用原则与实践说明：整洁的代码如何让软件更可持续。"),
    ("9787535732309", "时间简史", "史蒂芬·霍金", "科学", "湖南科学技术出版社", 2010, 2, "sky", "关于宇宙起源、黑洞与时间本质的经典科普。"),
    ("9787508633558", "自私的基因", "理查德·道金斯", "科学", "中信出版社", 2012, 2, "lavender", "从基因视角理解生命演化与合作行为。"),
    ("9787100074537", "国富论", "亚当·斯密", "经济管理", "商务印书馆", 2011, 1, "rose", "现代经济学的奠基之作，理解分工、市场与财富增长。"),
    ("9787508684031", "原则", "瑞·达利欧", "经济管理", "中信出版社", 2018, 2, "umber", "把经验提炼为可复用的原则，讨论决策、组织与成长。"),
    ("9787100074773", "理想国", "柏拉图", "哲学", "商务印书馆", 2012, 2, "dusk", "围绕正义、城邦与灵魂，展开西方政治哲学的源头对话。"),
    ("9787108020833", "存在与时间", "马丁·海德格尔", "哲学", "生活·读书·新知三联书店", 2006, 1, "navy", "二十世纪哲学的重要著作，追问存在与时间的关系。"),
]

DEMO_ACCOUNTS = [
    ("2024214372", "王家浩", "BookNest@2026", "admin"),
    ("2024000001", "示例读者", "Reader@2026", "reader"),
]


def seed_database(conn: sqlite3.Connection) -> None:
    """只向空表写入演示数据，重启不会重复插入或覆盖真实业务数据。"""
    now = to_iso(utcnow())
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        for student_id, name, password, role in DEMO_ACCOUNTS:
            conn.execute(
                "INSERT INTO users(student_id, name, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
                (student_id, name, hash_password(password), role, now),
            )
    if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO categories(name, description) VALUES (?, ?)", CATEGORIES
        )
    if conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
        category_ids = {
            row["name"]: row["id"]
            for row in conn.execute("SELECT id, name FROM categories").fetchall()
        }
        for isbn, title, author, category, publisher, year, copies, tone, desc in BOOKS:
            conn.execute(
                """INSERT INTO books(isbn, title, author, category_id, publisher, publish_year,
                       total_copies, available_copies, description, cover_tone, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    isbn,
                    title,
                    author,
                    category_ids[category],
                    publisher,
                    year,
                    copies,
                    copies,
                    tone,
                    desc,
                    now,
                    now,
                ),
            )
    conn.commit()
