from __future__ import annotations

import base64
import binascii
import mimetypes
import re
import secrets
from pathlib import Path
from typing import Any

from backend.user_store import ServiceError, UserStore, serialize_datetime, to_db_datetime


VALID_RECOMMENDATION_STATUSES = {"推荐中", "待调整", "已停用"}
ALLOWED_IMAGE_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_SIZE = 8 * 1024 * 1024
IMAGE_DATA_PATTERN = re.compile(r"^data:(image/(?:jpeg|png|webp));base64,(.+)$", re.DOTALL)
RECOMMENDATION_COLUMNS = """
    id, title, category, location, excerpt, heat, status, created_by, created_at, updated_at,
    image_path
"""
MIME_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


class RecommendationStore:
    def __init__(self, database: UserStore):
        self.database = database
        self.project_root = Path(__file__).resolve().parent.parent
        self.upload_directory = self.project_root / "uploads" / "recommendations"

    def resolve_image_path(self, stored_path: str) -> Path:
        image_path = (self.project_root / stored_path).resolve()
        if not image_path.is_relative_to(self.project_root) or not image_path.is_file():
            raise ServiceError("未找到推荐图片。", 404)
        return image_path

    def save_image(self, image_data: bytes, mime_type: str) -> str:
        self.upload_directory.mkdir(parents=True, exist_ok=True)
        extension = MIME_EXTENSIONS[mime_type]
        image_path = self.upload_directory / f"{secrets.token_hex(16)}{extension}"
        image_path.write_bytes(image_data)
        return image_path.relative_to(self.project_root).as_posix()

    def delete_managed_image(self, stored_path: str | None) -> None:
        if not stored_path:
            return
        image_path = (self.project_root / stored_path).resolve()
        if image_path.is_relative_to(self.upload_directory.resolve()) and image_path.is_file():
            image_path.unlink()

    @staticmethod
    def serialize(row: dict[str, Any]) -> dict[str, Any]:
        illustration_map = {
            "乡村趣事": "brush",
            "路线分享": "service",
            "民宿体验": "loan",
            "活动见闻": "job",
        }
        has_image = bool(row.get("image_path"))
        image_url = f"/api/recommendations/{row['id']}/image?v={int(row['updated_at'].timestamp())}" if has_image else ""
        return {
            "id": row["id"],
            "title": row["title"],
            "category": row["category"],
            "location": row["location"],
            "excerpt": row["excerpt"],
            "heat": row["heat"],
            "status": row["status"],
            "hasImage": has_image,
            "imageUrl": image_url,
            "image": image_url,
            "tag": row["category"],
            "level": "精选推荐" if row["status"] == "推荐中" else row["status"],
            "caseText": row["excerpt"],
            "tip": f"地点：{row['location']} · 热度 {row['heat']}",
            "illustration": illustration_map.get(row["category"], "friend"),
            "createdBy": row["created_by"],
            "createdAt": serialize_datetime(row["created_at"]),
            "updatedAt": serialize_datetime(row["updated_at"]),
        }

    @staticmethod
    def validate_payload(
        payload: dict[str, Any],
        current: dict[str, Any] | None = None,
        *,
        require_image: bool = False,
    ) -> dict[str, Any]:
        source = current or {}
        title = str(payload.get("title", source.get("title", ""))).strip()
        category = str(payload.get("category", source.get("category", ""))).strip()
        location = str(payload.get("location", source.get("location", ""))).strip()
        excerpt = str(payload.get("excerpt", source.get("excerpt", ""))).strip()
        status = str(payload.get("status", source.get("status", "待调整"))).strip()
        image_path = source.get("image_path")
        new_image_data = None
        new_image_mime = None

        if "imageData" in payload:
            encoded_image = str(payload.get("imageData", "")).strip()
            match = IMAGE_DATA_PATTERN.fullmatch(encoded_image)
            if not match or match.group(1) not in ALLOWED_IMAGE_MIME_TYPES:
                raise ServiceError("推荐图片仅支持 JPG、PNG 或 WebP 格式。")
            try:
                new_image_data = base64.b64decode(match.group(2), validate=True)
            except (binascii.Error, ValueError) as error:
                raise ServiceError("推荐图片内容无效，请重新选择图片。") from error
            new_image_mime = match.group(1)

        if new_image_data and len(new_image_data) > MAX_IMAGE_SIZE:
            raise ServiceError("推荐图片不能超过 8MB。")
        if require_image and not image_path and not new_image_data:
            raise ServiceError("请上传推荐图片。")

        try:
            heat = int(payload.get("heat", source.get("heat", 0)))
        except (TypeError, ValueError) as error:
            raise ServiceError("推荐热度必须是整数。") from error

        if len(title) < 6 or len(title) > 160:
            raise ServiceError("推荐标题长度应为 6 到 160 个字符。")
        if not category or len(category) > 50:
            raise ServiceError("请填写不超过 50 个字符的场景分类。")
        if len(location) < 2 or len(location) > 100:
            raise ServiceError("推荐地点长度应为 2 到 100 个字符。")
        if len(excerpt) < 10 or len(excerpt) > 2000:
            raise ServiceError("内容摘要长度应为 10 到 2000 个字符。")
        if heat < 0:
            raise ServiceError("推荐热度不能小于 0。")
        if status not in VALID_RECOMMENDATION_STATUSES:
            raise ServiceError("推荐状态无效。")

        return {
            "title": title,
            "category": category,
            "location": location,
            "excerpt": excerpt,
            "heat": heat,
            "status": status,
            "imagePath": image_path,
            "newImageData": new_image_data,
            "newImageMime": new_image_mime,
        }

    def list(self, search: str = "", category: str = "all", status: str = "all") -> list[dict[str, Any]]:
        if status != "all" and status not in VALID_RECOMMENDATION_STATUSES:
            raise ServiceError("筛选状态无效。")

        clauses = ["1 = 1"]
        parameters: list[Any] = []
        if category != "all":
            clauses.append("category = %s")
            parameters.append(category)
        if status != "all":
            clauses.append("status = %s")
            parameters.append(status)
        if search.strip():
            keyword = f"%{search.strip()}%"
            clauses.append("(title LIKE %s OR location LIKE %s OR excerpt LIKE %s)")
            parameters.extend((keyword, keyword, keyword))

        query = f"SELECT {RECOMMENDATION_COLUMNS} FROM recommendations WHERE {' AND '.join(clauses)} ORDER BY updated_at DESC, id DESC"
        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, parameters)
                rows = cursor.fetchall()
        return [self.serialize(row) for row in rows]

    def public_list(self, search: str = "", category: str = "all") -> list[dict[str, Any]]:
        return self.list(search=search, category=category, status="推荐中")

    def get_image(self, recommendation_id: int) -> tuple[bytes, str]:
        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT image_path FROM recommendations WHERE id = %s",
                    (recommendation_id,),
                )
                row = cursor.fetchone()
        if not row or not row["image_path"]:
            raise ServiceError("未找到推荐图片。", 404)
        image_path = self.resolve_image_path(row["image_path"])
        mime_type = mimetypes.guess_type(image_path.name)[0] or "application/octet-stream"
        return image_path.read_bytes(), mime_type

    def stats(self) -> dict[str, Any]:
        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT status, COUNT(*) AS count FROM recommendations GROUP BY status")
                statuses = {row["status"]: int(row["count"]) for row in cursor.fetchall()}
                cursor.execute("SELECT category, COUNT(*) AS count FROM recommendations GROUP BY category ORDER BY count DESC")
                categories = [
                    {"label": row["category"], "count": int(row["count"])}
                    for row in cursor.fetchall()
                ]
                cursor.execute("SELECT COUNT(*) AS count FROM recommendations")
                total = int(cursor.fetchone()["count"])

        return {
            "total": total,
            "active": statuses.get("推荐中", 0),
            "pending": statuses.get("待调整", 0),
            "disabled": statuses.get("已停用", 0),
            "categories": categories,
        }

    def create(self, payload: dict[str, Any], actor_id: int) -> dict[str, Any]:
        values = self.validate_payload(payload, require_image=True)
        now = to_db_datetime()
        image_path = self.save_image(values["newImageData"], values["newImageMime"])
        try:
            with self.database.connection(commit=True) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO recommendations
                            (title, category, location, excerpt, image_path,
                             heat, status, created_by, created_at, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            values["title"],
                            values["category"],
                            values["location"],
                            values["excerpt"],
                            image_path,
                            values["heat"],
                            values["status"],
                            actor_id,
                            now,
                            now,
                        ),
                    )
                    recommendation_id = cursor.lastrowid
                    cursor.execute(
                        f"SELECT {RECOMMENDATION_COLUMNS} FROM recommendations WHERE id = %s",
                        (recommendation_id,),
                    )
                    row = cursor.fetchone()
        except Exception:
            self.delete_managed_image(image_path)
            raise
        return self.serialize(row)

    def update(self, recommendation_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM recommendations WHERE id = %s FOR UPDATE", (recommendation_id,))
                current = cursor.fetchone()
                if not current:
                    raise ServiceError("未找到要编辑的推荐内容。", 404)
                values = self.validate_payload(payload, current)
                old_image_path = current.get("image_path")
                new_image_path = old_image_path
                if values["newImageData"]:
                    new_image_path = self.save_image(values["newImageData"], values["newImageMime"])
                try:
                    cursor.execute(
                        """
                        UPDATE recommendations
                        SET title = %s, category = %s, location = %s, excerpt = %s,
                            image_path = %s, heat = %s, status = %s, updated_at = %s
                        WHERE id = %s
                        """,
                        (
                            values["title"],
                            values["category"],
                            values["location"],
                            values["excerpt"],
                            new_image_path,
                            values["heat"],
                            values["status"],
                            to_db_datetime(),
                            recommendation_id,
                        ),
                    )
                    cursor.execute(
                        f"SELECT {RECOMMENDATION_COLUMNS} FROM recommendations WHERE id = %s",
                        (recommendation_id,),
                    )
                    row = cursor.fetchone()
                except Exception:
                    if new_image_path != old_image_path:
                        self.delete_managed_image(new_image_path)
                    raise
        if new_image_path != old_image_path:
            self.delete_managed_image(old_image_path)
        return self.serialize(row)

    def delete(self, recommendation_id: int) -> None:
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT image_path FROM recommendations WHERE id = %s FOR UPDATE", (recommendation_id,))
                current = cursor.fetchone()
                if not current:
                    raise ServiceError("未找到要删除的推荐内容。", 404)
                cursor.execute("DELETE FROM recommendations WHERE id = %s", (recommendation_id,))
        self.delete_managed_image(current["image_path"])
