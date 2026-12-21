"""纯函数领域规则：借阅期限、续借判断与借阅状态派生。

作者：王家浩　学号：2024214372
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

# 软件设计说明书 §6：这些值是借阅业务唯一的口径来源。
LOAN_PERIOD_DAYS = 30
RENEW_PERIOD_DAYS = 15
MAX_RENEWALS = 1
MAX_ACTIVE_LOANS = 5

STATE_LABELS = {
    "borrowed": "借阅中",
    "renewed": "已续借",
    "overdue": "已逾期",
    "returned": "已归还",
}


class PolicyError(ValueError):
    """领域规则拒绝操作时抛出的可读错误。"""


def utcnow() -> datetime:
    """返回带 UTC 时区的当前时间。"""
    return datetime.now(timezone.utc)


def to_iso(value: datetime) -> str:
    """统一保存为秒精度的 UTC ISO-8601 字符串。"""
    if value.tzinfo is None:
        raise PolicyError("时间必须带有时区信息")
    return value.astimezone(timezone.utc).isoformat(timespec="seconds")


def from_iso(value: str) -> datetime:
    """解析数据库中的 ISO 时间。"""
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def compute_due_date(
    borrowed_at: datetime, days: int = LOAN_PERIOD_DAYS
) -> datetime:
    """按自然日计算到期时刻，保留借出时刻的时、分、秒。"""
    if borrowed_at.tzinfo is None:
        raise PolicyError("borrowed_at 必须带有时区信息")
    if days <= 0:
        raise PolicyError("借阅天数必须大于 0")
    return borrowed_at + timedelta(days=days)


def loan_state(loan: Mapping[str, Any], now: datetime | None = None) -> str:
    """从借阅记录和当前时间派生四种业务状态。

    返回值是 borrowed / renewed / overdue / returned 之一。
    """
    if loan.get("returned_at"):
        return "returned"
    now = now or utcnow()
    due_at = from_iso(str(loan["due_at"]))
    if now > due_at:
        return "overdue"
    if int(loan.get("renewed_count", 0)) > 0:
        return "renewed"
    return "borrowed"


def renewal_decision(
    loan: Mapping[str, Any], now: datetime | None = None
) -> tuple[bool, str]:
    """返回是否允许续借以及面向用户的原因。"""
    state = loan_state(loan, now)
    if state == "returned":
        return False, "该图书已归还，不能续借"
    if state == "overdue":
        return False, "图书已逾期，请先归还后再重新借阅"
    if int(loan.get("renewed_count", 0)) >= MAX_RENEWALS:
        return False, f"每笔借阅最多续借 {MAX_RENEWALS} 次，已使用续借机会"
    return True, "可续借"


def renew_due_date(due_at: datetime) -> datetime:
    """在原到期日基础上顺延一个续借周期。"""
    if due_at.tzinfo is None:
        raise PolicyError("due_at 必须带有时区信息")
    return due_at + timedelta(days=RENEW_PERIOD_DAYS)
