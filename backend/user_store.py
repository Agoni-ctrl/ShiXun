from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator

import pymysql
from pymysql.cursors import DictCursor


PBKDF2_ITERATIONS = 600_000
SESSION_LIFETIME = timedelta(days=7)
VALID_ROLES = {"user", "admin"}
DATABASE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")


class ServiceError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class MySQLConfig:
    host: str = "127.0.0.1"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = "shixun"

    def __post_init__(self) -> None:
        if not DATABASE_NAME_PATTERN.fullmatch(self.database):
            raise ValueError("MYSQL_DATABASE 只能包含字母、数字和下划线。")

    @classmethod
    def from_env(cls) -> "MySQLConfig":
        return cls(
            host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
            port=int(os.environ.get("MYSQL_PORT", "3306")),
            user=os.environ.get("MYSQL_USER", "root"),
            password=os.environ.get("MYSQL_PASSWORD", ""),
            database=os.environ.get("MYSQL_DATABASE", "shixun"),
        )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_db_datetime(value: datetime | None = None) -> datetime:
    current = value or utc_now()
    return current.astimezone(timezone.utc).replace(tzinfo=None)


def serialize_datetime(value: datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return value.replace(tzinfo=timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
        return hmac.compare_digest(actual.hex(), digest_hex)
    except (AttributeError, TypeError, ValueError):
        return False


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class UserStore:
    def __init__(self, config: MySQLConfig):
        self.config = config
        self.schema_path = Path(__file__).with_name("schema.sql")

    @contextmanager
    def connection(self, *, include_database: bool = True, commit: bool = False) -> Iterator[pymysql.Connection]:
        options: dict[str, Any] = {
            "host": self.config.host,
            "port": self.config.port,
            "user": self.config.user,
            "password": self.config.password,
            "charset": "utf8mb4",
            "cursorclass": DictCursor,
            "autocommit": False,
            "connect_timeout": 5,
            "read_timeout": 10,
            "write_timeout": 10,
        }
        if include_database:
            options["database"] = self.config.database

        connection = pymysql.connect(**options)
        try:
            yield connection
            if commit:
                connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection(include_database=False, commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{self.config.database}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )

        statements = [statement.strip() for statement in self.schema_path.read_text(encoding="utf-8").split(";")]
        with self.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                for statement in statements:
                    if statement:
                        cursor.execute(statement)
                cursor.execute("SHOW COLUMNS FROM recommendations LIKE 'image_path'")
                if not cursor.fetchone():
                    cursor.execute(
                        "ALTER TABLE recommendations "
                        "ADD COLUMN image_path VARCHAR(500) NULL AFTER excerpt"
                    )

                cursor.execute("SHOW COLUMNS FROM recommendations LIKE 'image_data'")
                if cursor.fetchone():
                    project_root = self.schema_path.parent.parent
                    upload_directory = project_root / "uploads" / "recommendations"
                    upload_directory.mkdir(parents=True, exist_ok=True)
                    cursor.execute(
                        "SELECT id, image_data, image_mime, image_path "
                        "FROM recommendations WHERE image_data IS NOT NULL"
                    )
                    extension_map = {
                        "image/jpeg": ".jpg",
                        "image/png": ".png",
                        "image/webp": ".webp",
                    }
                    for recommendation in cursor.fetchall():
                        if recommendation["image_path"]:
                            continue
                        extension = extension_map.get(recommendation["image_mime"], ".bin")
                        image_path = upload_directory / f"legacy-{recommendation['id']}{extension}"
                        image_path.write_bytes(bytes(recommendation["image_data"]))
                        cursor.execute(
                            "UPDATE recommendations SET image_path = %s WHERE id = %s",
                            (image_path.relative_to(project_root).as_posix(), recommendation["id"]),
                        )
                    cursor.execute(
                        "ALTER TABLE recommendations DROP COLUMN image_data, DROP COLUMN image_mime"
                    )
                cursor.execute("SELECT COUNT(*) AS count FROM users")
                now = to_db_datetime()
                if not cursor.fetchone()["count"]:
                    cursor.executemany(
                        """
                        INSERT INTO users (account, display_name, role, password_hash, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            ("traveler01", "乡野旅人", "user", hash_password("123456"), now, now),
                            ("admin01", "平台管理员", "admin", hash_password("123456"), now, now),
                        ),
                    )

                cursor.execute("SELECT COUNT(*) AS count FROM community_posts")
                if not cursor.fetchone()["count"]:
                    cursor.executemany(
                        """
                        INSERT INTO community_posts
                            (author_id, author_name, author_role, title, category, location, excerpt,
                             images_json, tags_json, likes_count, favorites_count, shares_count,
                             comments_count, featured, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            (
                                None,
                                "山风慢慢",
                                "周末体验官",
                                "傍晚的青石古巷，比白天更值得慢慢逛",
                                "乡村趣事",
                                "青石古巷",
                                "刚好碰到村口的小型即兴表演，游客不多，整条巷子都很松弛。",
                                "[]",
                                '["古村漫游", "傍晚氛围", "轻松治愈"]',
                                86,
                                34,
                                12,
                                18,
                                True,
                                now,
                                now,
                            ),
                            (
                                None,
                                "田田周末记",
                                "亲子出行用户",
                                "带小朋友去采摘，半天这样排刚刚好",
                                "路线分享",
                                "果香采摘园",
                                "上午采摘，午后溪边休息，路线不累，也方便拍照和补给。",
                                "[]",
                                '["亲子周末", "采摘", "半日路线"]',
                                61,
                                40,
                                20,
                                11,
                                False,
                                now,
                                now,
                            ),
                            (
                                None,
                                "住进风景里",
                                "民宿爱好者",
                                "这家田野民宿适合安静住一晚，清晨视野很值",
                                "民宿体验",
                                "稻田栖居",
                                "不是花哨路线，但窗外田景和清晨雾气真的会让人想多待一会。",
                                "[]",
                                '["精品民宿", "田园清晨", "慢旅行"]',
                                49,
                                29,
                                9,
                                7,
                                False,
                                now,
                                now,
                            ),
                            (
                                None,
                                "阿满在路上",
                                "摄影爱好者",
                                "赶上晒秋活动，半小时就拍满了相册",
                                "活动见闻",
                                "云溪晒场",
                                "现场有手作摊和小型演出，色彩层次很满，适合边逛边拍。",
                                "[]",
                                '["晒秋活动", "出片点", "周末集市"]',
                                73,
                                25,
                                15,
                                10,
                                False,
                                now,
                                now,
                            ),
                        ),
                    )

                cursor.execute("SELECT COUNT(*) AS count FROM recommendations")
                if not cursor.fetchone()["count"]:
                    cursor.execute("SELECT id FROM users WHERE role = 'admin' ORDER BY id LIMIT 1")
                    admin = cursor.fetchone()
                    created_by = admin["id"] if admin else None
                    cursor.executemany(
                        """
                        INSERT INTO recommendations
                            (title, category, location, excerpt, heat, status, created_by, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            (
                                "傍晚的青石古巷，比白天更值得慢慢逛",
                                "乡村趣事",
                                "青石古巷",
                                "傍晚游客较少，适合慢慢感受古巷氛围和村落生活。",
                                132,
                                "推荐中",
                                created_by,
                                now,
                                now,
                            ),
                            (
                                "带小朋友去采摘，半天这样排刚刚好",
                                "路线分享",
                                "果香采摘园",
                                "上午采摘，午后溪边休息，路线轻松且方便拍照补给。",
                                121,
                                "推荐中",
                                created_by,
                                now,
                                now,
                            ),
                            (
                                "这家田野民宿适合安静住一晚，清晨视野很值",
                                "民宿体验",
                                "稻田栖居",
                                "窗外田景和清晨雾气很有特色，适合周末慢旅行。",
                                87,
                                "待调整",
                                created_by,
                                now,
                                now,
                            ),
                            (
                                "赶上晒秋活动，半小时就拍满了相册",
                                "活动见闻",
                                "云溪晒场",
                                "现场有手作摊和小型演出，适合边逛边拍。",
                                113,
                                "推荐中",
                                created_by,
                                now,
                                now,
                            ),
                        ),
                    )

                category_images = {
                    "乡村趣事": "归档/青石古巷漫游.jpg",
                    "路线分享": "归档/果香采摘园.jpg",
                    "民宿体验": "归档/稻田栖居民宿带.png",
                    "活动见闻": "归档/云溪茶谷.jpeg",
                }
                cursor.execute("SELECT id, category FROM recommendations WHERE image_path IS NULL")
                for recommendation in cursor.fetchall():
                    image_path = category_images.get(recommendation["category"], "归档/青石古巷漫游.jpg")
                    cursor.execute(
                        "UPDATE recommendations SET image_path = %s WHERE id = %s",
                        (image_path, recommendation["id"]),
                    )

    def ping(self) -> bool:
        with self.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 AS ready")
                return cursor.fetchone()["ready"] == 1

    @staticmethod
    def serialize_user(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": row["id"],
            "account": row["account"],
            "displayName": row["display_name"],
            "role": row["role"],
            "createdAt": serialize_datetime(row["created_at"]),
            "updatedAt": serialize_datetime(row["updated_at"]),
            "lastLoginAt": serialize_datetime(row["last_login_at"]),
            "loginCount": row["login_count"],
        }

    @staticmethod
    def validate_payload(payload: dict[str, Any], require_password: bool) -> dict[str, str]:
        account = str(payload.get("account", "")).strip()
        display_name = str(payload.get("displayName", "")).strip()
        password = str(payload.get("password", "")).strip()
        role = str(payload.get("role", "user")).strip()

        if not account or (require_password and not password):
            raise ServiceError("请先填写完整账号和密码。")
        if len(account) < 3 or len(account) > 50:
            raise ServiceError("账号长度应为 3 到 50 个字符。")
        if any(character.isspace() for character in account):
            raise ServiceError("账号不能包含空格。")
        if password and len(password) < 6:
            raise ServiceError("密码至少 6 位。")
        if len(password) > 128:
            raise ServiceError("密码不能超过 128 位。")
        if len(display_name) > 50:
            raise ServiceError("昵称不能超过 50 个字符。")
        if role not in VALID_ROLES:
            raise ServiceError("账号角色无效。")

        return {
            "account": account,
            "displayName": display_name or account,
            "password": password,
            "role": role,
        }

    @staticmethod
    def _raise_integrity_error(error: pymysql.IntegrityError) -> None:
        if error.args and error.args[0] == 1062:
            raise ServiceError("该账号已存在。", 409) from error
        raise error

    def create_user(self, payload: dict[str, Any], allow_admin: bool = True) -> dict[str, Any]:
        values = self.validate_payload(payload, require_password=True)
        if not allow_admin:
            values["role"] = "user"
        now = to_db_datetime()

        try:
            with self.connection(commit=True) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO users
                            (account, display_name, role, password_hash, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            values["account"],
                            values["displayName"],
                            values["role"],
                            hash_password(values["password"]),
                            now,
                            now,
                        ),
                    )
                    user_id = cursor.lastrowid
                    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
                    row = cursor.fetchone()
        except pymysql.IntegrityError as error:
            self._raise_integrity_error(error)

        return self.serialize_user(row)

    def authenticate(
        self,
        account: str,
        password: str,
        role: str,
        ip_address: str = "",
        user_agent: str = "",
    ) -> tuple[str, dict[str, Any]]:
        account = str(account).strip()
        password = str(password).strip()
        role = str(role).strip()
        if not account or not password or role not in VALID_ROLES:
            raise ServiceError("请输入有效的账号、密码和登录类型。")

        now = utc_now()
        now_db = to_db_datetime(now)
        token = ""
        active_user = None
        valid = False

        with self.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM users WHERE account = %s AND role = %s AND is_active = 1",
                    (account, role),
                )
                row = cursor.fetchone()
                valid = bool(row and verify_password(password, row["password_hash"]))
                cursor.execute(
                    """
                    INSERT INTO login_records
                        (user_id, account, role, success, failure_reason, ip_address, user_agent, logged_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        row["id"] if row else None,
                        account,
                        role,
                        int(valid),
                        None if valid else "invalid_credentials",
                        ip_address[:64],
                        user_agent[:300],
                        now_db,
                    ),
                )
                if valid:
                    cursor.execute(
                        "UPDATE users SET last_login_at = %s, login_count = login_count + 1 WHERE id = %s",
                        (now_db, row["id"]),
                    )
                    token = secrets.token_urlsafe(32)
                    cursor.execute(
                        """
                        INSERT INTO user_sessions
                            (user_id, token_hash, created_at, last_seen_at, expires_at, ip_address, user_agent)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            row["id"],
                            token_digest(token),
                            now_db,
                            now_db,
                            to_db_datetime(now + SESSION_LIFETIME),
                            ip_address[:64],
                            user_agent[:300],
                        ),
                    )
                    cursor.execute("SELECT * FROM users WHERE id = %s", (row["id"],))
                    active_user = cursor.fetchone()

        if not valid:
            raise ServiceError("账号、密码或登录类型不匹配。", 401)
        return token, self.serialize_user(active_user)

    def get_session_user(self, token: str, touch: bool = True) -> dict[str, Any] | None:
        if not token:
            return None
        now = to_db_datetime()
        with self.connection(commit=touch) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT users.*, user_sessions.id AS session_id
                    FROM user_sessions
                    JOIN users ON users.id = user_sessions.user_id
                    WHERE user_sessions.token_hash = %s
                      AND user_sessions.revoked_at IS NULL
                      AND user_sessions.expires_at > %s
                      AND users.is_active = 1
                    """,
                    (token_digest(token), now),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                if touch:
                    cursor.execute(
                        "UPDATE user_sessions SET last_seen_at = %s WHERE id = %s",
                        (now, row["session_id"]),
                    )
        return self.serialize_user(row)

    def revoke_session(self, token: str) -> None:
        if not token:
            return
        with self.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE user_sessions SET revoked_at = %s WHERE token_hash = %s AND revoked_at IS NULL",
                    (to_db_datetime(), token_digest(token)),
                )

    def list_users(self, search: str = "", role: str = "all") -> list[dict[str, Any]]:
        if role not in VALID_ROLES | {"all"}:
            raise ServiceError("筛选角色无效。")
        clauses = ["is_active = 1"]
        parameters: list[Any] = []
        if role != "all":
            clauses.append("role = %s")
            parameters.append(role)
        if search:
            clauses.append("(account LIKE %s OR display_name LIKE %s)")
            keyword = f"%{search.strip()}%"
            parameters.extend((keyword, keyword))

        query = f"SELECT * FROM users WHERE {' AND '.join(clauses)} ORDER BY created_at DESC, id DESC"
        with self.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, parameters)
                rows = cursor.fetchall()
        return [self.serialize_user(row) for row in rows]

    def get_stats(self) -> dict[str, int]:
        now = utc_now()
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        with self.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT role, COUNT(*) AS count FROM users WHERE is_active = 1 GROUP BY role")
                role_counts = {row["role"]: row["count"] for row in cursor.fetchall()}
                cursor.execute(
                    "SELECT COUNT(*) AS count FROM user_sessions WHERE revoked_at IS NULL AND expires_at > %s",
                    (to_db_datetime(now),),
                )
                active_sessions = cursor.fetchone()["count"]
                cursor.execute(
                    "SELECT COUNT(*) AS count FROM login_records WHERE success = 1 AND logged_at >= %s",
                    (to_db_datetime(today),),
                )
                logins_today = cursor.fetchone()["count"]
                cursor.execute("SELECT COALESCE(SUM(login_count), 0) AS count FROM users WHERE is_active = 1")
                total_logins = cursor.fetchone()["count"]

        users = int(role_counts.get("user", 0))
        admins = int(role_counts.get("admin", 0))
        return {
            "total": users + admins,
            "users": users,
            "admins": admins,
            "activeSessions": int(active_sessions),
            "loginsToday": int(logins_today),
            "totalLogins": int(total_logins),
        }

    def update_user(self, user_id: int, payload: dict[str, Any], actor_id: int) -> dict[str, Any]:
        try:
            with self.connection(commit=True) as connection:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT * FROM users WHERE id = %s AND is_active = 1 FOR UPDATE", (user_id,))
                    current = cursor.fetchone()
                    if not current:
                        raise ServiceError("未找到要修改的账号。", 404)

                    merged = {
                        "account": payload.get("account", current["account"]),
                        "displayName": payload.get("displayName", current["display_name"]),
                        "password": payload.get("password", ""),
                        "role": payload.get("role", current["role"]),
                    }
                    values = self.validate_payload(merged, require_password=False)
                    if user_id == actor_id and values["role"] != "admin":
                        raise ServiceError("不能把当前登录的管理员账号改成普通用户。")
                    if current["role"] == "admin" and values["role"] != "admin":
                        cursor.execute("SELECT COUNT(*) AS count FROM users WHERE role = 'admin' AND is_active = 1")
                        if cursor.fetchone()["count"] <= 1:
                            raise ServiceError("至少需要保留一个管理员账号。")

                    assignments = ["account = %s", "display_name = %s", "role = %s", "updated_at = %s"]
                    parameters: list[Any] = [
                        values["account"],
                        values["displayName"],
                        values["role"],
                        to_db_datetime(),
                    ]
                    if values["password"]:
                        assignments.append("password_hash = %s")
                        parameters.append(hash_password(values["password"]))
                    parameters.append(user_id)
                    cursor.execute(f"UPDATE users SET {', '.join(assignments)} WHERE id = %s", parameters)
                    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
                    row = cursor.fetchone()
        except pymysql.IntegrityError as error:
            self._raise_integrity_error(error)

        return self.serialize_user(row)

    def delete_user(self, user_id: int, actor_id: int) -> None:
        if user_id == actor_id:
            raise ServiceError("当前登录的管理员账号不能直接删除。")
        with self.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE id = %s AND is_active = 1 FOR UPDATE", (user_id,))
                row = cursor.fetchone()
                if not row:
                    raise ServiceError("未找到要删除的账号。", 404)
                if row["role"] == "admin":
                    cursor.execute("SELECT COUNT(*) AS count FROM users WHERE role = 'admin' AND is_active = 1")
                    if cursor.fetchone()["count"] <= 1:
                        raise ServiceError("至少需要保留一个管理员账号。")
                cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
