from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from backend.user_store import ServiceError, UserStore, serialize_datetime, to_db_datetime


VALID_REACTION_ACTIONS = {"like", "favorite", "share"}
VALID_SORTS = {"latest", "popular"}


def decode_json_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if not value:
        return []
    try:
        decoded = json.loads(value)
        return decoded if isinstance(decoded, list) else []
    except (TypeError, ValueError):
        return []


def relative_time(value: datetime | None) -> str:
    if not value:
        return "刚刚"
    created = value.replace(tzinfo=timezone.utc)
    seconds = max(0, int((datetime.now(timezone.utc) - created).total_seconds()))
    if seconds < 60:
        return "刚刚"
    if seconds < 3600:
        return f"{seconds // 60}分钟前"
    if seconds < 86400:
        return f"{seconds // 3600}小时前"
    if seconds < 172800:
        return "昨天"
    if seconds < 604800:
        return f"{seconds // 86400}天前"
    return value.strftime("%Y-%m-%d")


class CommunityStore:
    def __init__(self, database: UserStore):
        self.database = database

    @staticmethod
    def serialize_comment(row: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": row["id"],
            "postId": row["post_id"],
            "authorId": row["author_id"],
            "author": row["author_name"],
            "content": row["content"],
            "time": relative_time(row["created_at"]),
            "createdAt": serialize_datetime(row["created_at"]),
        }

    @staticmethod
    def serialize_post(row: dict[str, Any], comments: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        images = [str(image) for image in decode_json_list(row.get("images_json")) if image]
        tags = [str(tag) for tag in decode_json_list(row.get("tags_json")) if tag]
        return {
            "id": row["id"],
            "authorId": row["author_id"],
            "author": row["author_name"],
            "role": row["author_role"],
            "title": row["title"],
            "category": row["category"],
            "location": row["location"],
            "excerpt": row["excerpt"],
            "images": images,
            "cover": images[0] if images else "",
            "tags": tags,
            "likes": int(row["likes_count"]),
            "favorites": int(row["favorites_count"]),
            "shares": int(row["shares_count"]),
            "comments": int(row["comments_count"]),
            "liked": bool(row.get("viewer_liked", 0)),
            "favorited": bool(row.get("viewer_favorited", 0)),
            "shared": bool(row.get("viewer_shared", 0)),
            "featured": bool(row["featured"]),
            "time": relative_time(row["created_at"]),
            "createdAt": serialize_datetime(row["created_at"]),
            "updatedAt": serialize_datetime(row["updated_at"]),
            "commentEntries": comments or [],
        }

    @staticmethod
    def validate_payload(payload: dict[str, Any], current: dict[str, Any] | None = None) -> dict[str, Any]:
        source = current or {}
        title = str(payload.get("title", source.get("title", ""))).strip()
        author = str(payload.get("author", source.get("author_name", ""))).strip()
        author_role = str(payload.get("role", source.get("author_role", "社区用户"))).strip()
        category = str(payload.get("category", source.get("category", ""))).strip()
        location = str(payload.get("location", source.get("location", "乡野社区"))).strip()
        excerpt = str(payload.get("excerpt", payload.get("content", source.get("excerpt", "")))).strip()
        images = payload.get("images", decode_json_list(source.get("images_json")))
        tags = payload.get("tags", decode_json_list(source.get("tags_json")))
        featured = bool(payload.get("featured", source.get("featured", False)))

        if not isinstance(images, list) or len(images) > 6 or any(not isinstance(image, str) for image in images):
            raise ServiceError("帖子图片格式无效，最多上传 6 张图片。")
        if sum(len(image.encode("utf-8")) for image in images) > 30 * 1024 * 1024:
            raise ServiceError("帖子图片总大小不能超过 30MB。")
        if not isinstance(tags, list):
            raise ServiceError("帖子标签格式无效。")
        normalized_tags = [str(tag).strip() for tag in tags if str(tag).strip()]
        if len(normalized_tags) > 8 or any(len(tag) > 30 for tag in normalized_tags):
            raise ServiceError("帖子最多设置 8 个标签，每个标签不超过 30 个字符。")

        counts: dict[str, int] = {}
        for field, source_field, label in (
            ("likes", "likes_count", "点赞数"),
            ("favorites", "favorites_count", "收藏数"),
            ("shares", "shares_count", "分享数"),
            ("comments", "comments_count", "评论数"),
        ):
            try:
                counts[field] = int(payload.get(field, source.get(source_field, 0)))
            except (TypeError, ValueError) as error:
                raise ServiceError(f"{label}必须是整数。") from error
            if counts[field] < 0:
                raise ServiceError(f"{label}不能小于 0。")

        if len(title) < 6 or len(title) > 160:
            raise ServiceError("帖子标题长度应为 6 到 160 个字符。")
        if not author or len(author) > 50:
            raise ServiceError("请填写不超过 50 个字符的作者名称。")
        if not author_role or len(author_role) > 50:
            raise ServiceError("作者身份不能超过 50 个字符。")
        if not category or len(category) > 50:
            raise ServiceError("请填写不超过 50 个字符的内容分类。")
        if not location or len(location) > 100:
            raise ServiceError("请填写不超过 100 个字符的地点。")
        if len(excerpt) < 10 or len(excerpt) > 5000:
            raise ServiceError("帖子内容长度应为 10 到 5000 个字符。")

        return {
            "title": title,
            "author": author,
            "role": author_role,
            "category": category,
            "location": location,
            "excerpt": excerpt,
            "images": images,
            "tags": normalized_tags or [category, "用户分享"],
            "featured": featured,
            **counts,
        }

    def _fetch_posts(
        self,
        viewer_id: int,
        *,
        search: str = "",
        category: str = "all",
        sort: str = "latest",
        post_id: int | None = None,
    ) -> list[dict[str, Any]]:
        if sort not in VALID_SORTS:
            raise ServiceError("社区内容排序方式无效。")

        clauses = ["1 = 1"]
        parameters: list[Any] = [viewer_id]
        if post_id is not None:
            clauses.append("p.id = %s")
            parameters.append(post_id)
        if category != "all":
            clauses.append("p.category = %s")
            parameters.append(category)
        if search.strip():
            keyword = f"%{search.strip()}%"
            clauses.append(
                "(p.title LIKE %s OR p.author_name LIKE %s OR p.location LIKE %s OR p.excerpt LIKE %s)"
            )
            parameters.extend((keyword, keyword, keyword, keyword))

        order_by = (
            "p.likes_count + p.comments_count + p.shares_count DESC, p.updated_at DESC"
            if sort == "popular"
            else "p.updated_at DESC, p.id DESC"
        )
        query = f"""
            SELECT p.*, COALESCE(r.liked, 0) AS viewer_liked,
                   COALESCE(r.favorited, 0) AS viewer_favorited,
                   COALESCE(r.shared, 0) AS viewer_shared
            FROM community_posts AS p
            LEFT JOIN community_post_reactions AS r
              ON r.post_id = p.id AND r.user_id = %s
            WHERE {' AND '.join(clauses)}
            ORDER BY {order_by}
        """

        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, parameters)
                rows = cursor.fetchall()
                post_ids = [row["id"] for row in rows]
                comments_by_post: dict[int, list[dict[str, Any]]] = {item_id: [] for item_id in post_ids}
                if post_ids:
                    placeholders = ", ".join(["%s"] * len(post_ids))
                    cursor.execute(
                        f"""
                        SELECT * FROM community_comments
                        WHERE post_id IN ({placeholders})
                        ORDER BY created_at DESC, id DESC
                        """,
                        post_ids,
                    )
                    for comment in cursor.fetchall():
                        comments_by_post[comment["post_id"]].append(self.serialize_comment(comment))

        return [self.serialize_post(row, comments_by_post[row["id"]]) for row in rows]

    def list(
        self,
        viewer_id: int,
        search: str = "",
        category: str = "all",
        sort: str = "latest",
    ) -> list[dict[str, Any]]:
        return self._fetch_posts(viewer_id, search=search, category=category, sort=sort)

    def get(self, post_id: int, viewer_id: int) -> dict[str, Any]:
        posts = self._fetch_posts(viewer_id, post_id=post_id)
        if not posts:
            raise ServiceError("未找到社区帖子。", 404)
        return posts[0]

    def stats(self) -> dict[str, Any]:
        with self.database.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COUNT(*) AS posts,
                           COALESCE(SUM(comments_count), 0) AS comments,
                           COALESCE(SUM(likes_count), 0) AS likes,
                           COALESCE(SUM(favorites_count), 0) AS favorites,
                           COALESCE(SUM(shares_count), 0) AS shares
                    FROM community_posts
                    """
                )
                totals = cursor.fetchone()
                cursor.execute(
                    "SELECT category, COUNT(*) AS count FROM community_posts GROUP BY category ORDER BY count DESC"
                )
                categories = [
                    {"label": row["category"], "count": int(row["count"])} for row in cursor.fetchall()
                ]
        return {
            "posts": int(totals["posts"]),
            "comments": int(totals["comments"]),
            "likes": int(totals["likes"]),
            "favorites": int(totals["favorites"]),
            "shares": int(totals["shares"]),
            "categories": categories,
        }

    def create(self, payload: dict[str, Any], actor: dict[str, Any], *, admin: bool = False) -> dict[str, Any]:
        prepared = dict(payload)
        prepared.setdefault("author", actor.get("displayName") or actor["account"])
        prepared.setdefault("role", "后台发布" if admin else "社区用户")
        prepared.setdefault("location", "乡野社区")
        if not admin:
            prepared.update({"likes": 0, "favorites": 0, "shares": 0, "comments": 0, "featured": False})
        values = self.validate_payload(prepared)
        now = to_db_datetime()

        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO community_posts
                        (author_id, author_name, author_role, title, category, location, excerpt,
                         images_json, tags_json, likes_count, favorites_count, shares_count,
                         comments_count, featured, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        actor["id"],
                        values["author"],
                        values["role"],
                        values["title"],
                        values["category"],
                        values["location"],
                        values["excerpt"],
                        json.dumps(values["images"], ensure_ascii=False),
                        json.dumps(values["tags"], ensure_ascii=False),
                        values["likes"],
                        values["favorites"],
                        values["shares"],
                        values["comments"],
                        values["featured"],
                        now,
                        now,
                    ),
                )
                post_id = cursor.lastrowid
        return self.get(post_id, actor["id"])

    def update(self, post_id: int, payload: dict[str, Any], viewer_id: int) -> dict[str, Any]:
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM community_posts WHERE id = %s FOR UPDATE", (post_id,))
                current = cursor.fetchone()
                if not current:
                    raise ServiceError("未找到要编辑的社区帖子。", 404)
                values = self.validate_payload(payload, current)
                cursor.execute(
                    """
                    UPDATE community_posts
                    SET author_name = %s, author_role = %s, title = %s, category = %s,
                        location = %s, excerpt = %s, images_json = %s, tags_json = %s,
                        likes_count = %s, favorites_count = %s, shares_count = %s,
                        comments_count = %s, featured = %s, updated_at = %s
                    WHERE id = %s
                    """,
                    (
                        values["author"],
                        values["role"],
                        values["title"],
                        values["category"],
                        values["location"],
                        values["excerpt"],
                        json.dumps(values["images"], ensure_ascii=False),
                        json.dumps(values["tags"], ensure_ascii=False),
                        values["likes"],
                        values["favorites"],
                        values["shares"],
                        values["comments"],
                        values["featured"],
                        to_db_datetime(),
                        post_id,
                    ),
                )
        return self.get(post_id, viewer_id)

    def delete(self, post_id: int) -> None:
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM community_posts WHERE id = %s", (post_id,))
                if not cursor.rowcount:
                    raise ServiceError("未找到要删除的社区帖子。", 404)

    def react(self, post_id: int, actor_id: int, action: str) -> dict[str, Any]:
        if action not in VALID_REACTION_ACTIONS:
            raise ServiceError("社区互动类型无效。")

        field = {"like": "liked", "favorite": "favorited", "share": "shared"}[action]
        count_field = {"like": "likes_count", "favorite": "favorites_count", "share": "shares_count"}[action]
        now = to_db_datetime()
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM community_posts WHERE id = %s FOR UPDATE", (post_id,))
                if not cursor.fetchone():
                    raise ServiceError("未找到社区帖子。", 404)
                cursor.execute(
                    "SELECT liked, favorited, shared FROM community_post_reactions WHERE post_id = %s AND user_id = %s",
                    (post_id, actor_id),
                )
                reaction = cursor.fetchone() or {"liked": 0, "favorited": 0, "shared": 0}
                old_value = bool(reaction[field])
                new_value = True if action == "share" else not old_value
                delta = int(new_value) - int(old_value)
                reaction[field] = int(new_value)
                cursor.execute(
                    """
                    INSERT INTO community_post_reactions
                        (post_id, user_id, liked, favorited, shared, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE liked = VALUES(liked), favorited = VALUES(favorited),
                                            shared = VALUES(shared), updated_at = VALUES(updated_at)
                    """,
                    (
                        post_id,
                        actor_id,
                        reaction["liked"],
                        reaction["favorited"],
                        reaction["shared"],
                        now,
                    ),
                )
                cursor.execute(
                    f"""
                    UPDATE community_posts
                    SET {count_field} = GREATEST(CAST({count_field} AS SIGNED) + %s, 0), updated_at = %s
                    WHERE id = %s
                    """,
                    (delta, now, post_id),
                )
        return self.get(post_id, actor_id)

    def add_comment(self, post_id: int, actor: dict[str, Any], content: str) -> dict[str, Any]:
        normalized = str(content).strip()
        if len(normalized) < 2 or len(normalized) > 1000:
            raise ServiceError("评论长度应为 2 到 1000 个字符。")

        now = to_db_datetime()
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM community_posts WHERE id = %s FOR UPDATE", (post_id,))
                if not cursor.fetchone():
                    raise ServiceError("未找到社区帖子。", 404)
                cursor.execute(
                    """
                    INSERT INTO community_comments (post_id, author_id, author_name, content, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (post_id, actor["id"], actor.get("displayName") or actor["account"], normalized, now),
                )
                cursor.execute(
                    "UPDATE community_posts SET comments_count = comments_count + 1, updated_at = %s WHERE id = %s",
                    (now, post_id),
                )
        return self.get(post_id, actor["id"])

    def delete_comment(self, comment_id: int, actor: dict[str, Any]) -> dict[str, Any]:
        with self.database.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM community_comments WHERE id = %s FOR UPDATE", (comment_id,))
                comment = cursor.fetchone()
                if not comment:
                    raise ServiceError("未找到要删除的评论。", 404)
                if comment["author_id"] != actor["id"] and actor["role"] != "admin":
                    raise ServiceError("只能删除自己发布的评论。", 403)
                cursor.execute("DELETE FROM community_comments WHERE id = %s", (comment_id,))
                cursor.execute(
                    """
                    UPDATE community_posts
                    SET comments_count = GREATEST(CAST(comments_count AS SIGNED) - 1, 0), updated_at = %s
                    WHERE id = %s
                    """,
                    (to_db_datetime(), comment["post_id"]),
                )
                post_id = comment["post_id"]
        return self.get(post_id, actor["id"])
