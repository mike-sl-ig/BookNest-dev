"""密码摘要与会话令牌工具。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import hashlib
import hmac
import secrets

PBKDF2_ITERATIONS = 210_000


def hash_password(password: str, *, salt: bytes | None = None) -> str:
    """使用随机盐的 PBKDF2-HMAC-SHA256 摘要，格式可自描述参数。"""
    if not isinstance(password, str) or not password:
        raise ValueError("密码不能为空")
    salt = salt if salt is not None else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    """使用常量时间比较校验密码；格式异常时按验证失败处理。"""
    try:
        algorithm, iterations, salt_hex, digest_hex = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, AttributeError):
        return False


def new_session_token() -> str:
    """生成 256 位随机会话令牌，仅返回给浏览器。"""
    return secrets.token_urlsafe(32)


def session_digest(token: str) -> str:
    """数据库只保存令牌摘要，泄露数据库不足以直接重放会话。"""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
