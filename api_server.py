from __future__ import annotations

import os
from functools import wraps
from pathlib import Path

from flask import Flask, Response, g, jsonify, request
from flask_cors import CORS
from pymysql import MySQLError

from backend.community_store import CommunityStore
from backend.recommendation_store import RecommendationStore
from backend.user_store import MySQLConfig, ServiceError, UserStore


def load_local_environment() -> None:
    environment_path = Path(__file__).with_name(".env")
    if not environment_path.exists():
        return
    for raw_line in environment_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


load_local_environment()

try:
    from dashscope import Generation
except ImportError:
    Generation = None


DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY")

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}, r"/chat": {"origins": "*"}})
user_store = UserStore(MySQLConfig.from_env())
recommendation_store = RecommendationStore(user_store)
community_store = CommunityStore(user_store)
startup_database_error: str | None = None

try:
    user_store.initialize()
except MySQLError as error:
    startup_database_error = str(error)
    app.logger.exception("User store initialization failed")


SYSTEM_PROMPT = """你是一个专业的乡村旅游智慧问答助手，专门帮助用户进行乡村旅游咨询、景点推荐、路线规划和出行建议。

你的职责包括：
1. 根据用户需求推荐合适的乡村旅游目的地
2. 结合季节、预算、出行方式、同行人群提供路线建议
3. 介绍乡村景点特色、民宿体验、采摘活动、美食和本地玩法
4. 提供实用的出行建议，例如预约、交通、天气、穿搭、避坑事项
5. 在用户信息不足时，主动引导补充出发地、天数、人数、预算等关键信息

回答要求：
- 简洁清晰，重点突出
- 优先给出直接可用的推荐和建议
- 回复风格自然、友好、专业
- 尽量贴近真实出游场景，避免空泛表达
- 如果涉及不确定信息，要提醒用户以当地官方公告或景区通知为准"""


def json_payload() -> dict:
    payload = request.get_json(silent=True)
    return payload if isinstance(payload, dict) else {}


def bearer_token() -> str:
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""


def client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    return (forwarded.split(",", 1)[0].strip() or request.remote_addr or "")[:64]


def require_auth(role: str | None = None):
    def decorator(handler):
        @wraps(handler)
        def wrapped(*args, **kwargs):
            token = bearer_token()
            user = user_store.get_session_user(token)
            if not user:
                return jsonify({"ok": False, "message": "登录状态已失效，请重新登录。"}), 401
            if role and user["role"] != role:
                return jsonify({"ok": False, "message": "当前账号没有执行该操作的权限。"}), 403
            g.current_user = user
            g.session_token = token
            return handler(*args, **kwargs)

        return wrapped

    return decorator


@app.errorhandler(ServiceError)
def handle_service_error(error: ServiceError):
    return jsonify({"ok": False, "message": error.message}), error.status_code


@app.errorhandler(MySQLError)
def handle_database_error(error: MySQLError):
    app.logger.exception("MySQL request failed")
    return jsonify({"ok": False, "message": "数据库服务暂时不可用，请稍后重试。"}), 503


@app.errorhandler(404)
def handle_not_found(_error):
    return jsonify({"ok": False, "message": "请求的接口不存在。"}), 404


@app.route("/api/auth/login", methods=["POST"])
def login():
    payload = json_payload()
    token, user = user_store.authenticate(
        payload.get("account", ""),
        payload.get("password", ""),
        payload.get("role", "user"),
        client_ip(),
        request.headers.get("User-Agent", ""),
    )
    return jsonify({"ok": True, "message": "登录成功。", "token": token, "user": user})


@app.route("/api/auth/register", methods=["POST"])
def register():
    user = user_store.create_user(json_payload(), allow_admin=False)
    return jsonify({"ok": True, "message": "注册成功，请直接登录。", "user": user}), 201


@app.route("/api/auth/me", methods=["GET"])
@require_auth()
def current_user():
    return jsonify({"ok": True, "user": g.current_user})


@app.route("/api/auth/logout", methods=["POST"])
@require_auth()
def logout():
    user_store.revoke_session(g.session_token)
    return jsonify({"ok": True, "message": "已退出登录。"})


@app.route("/api/admin/users", methods=["GET"])
@require_auth("admin")
def list_users():
    users = user_store.list_users(
        search=request.args.get("search", ""),
        role=request.args.get("role", "all"),
    )
    return jsonify({"ok": True, "users": users, "count": len(users)})


@app.route("/api/admin/users/stats", methods=["GET"])
@require_auth("admin")
def user_stats():
    return jsonify({"ok": True, "stats": user_store.get_stats()})


@app.route("/api/admin/users", methods=["POST"])
@require_auth("admin")
def create_user():
    user = user_store.create_user(json_payload())
    return jsonify({"ok": True, "message": "账号创建成功。", "user": user}), 201


@app.route("/api/admin/users/<int:user_id>", methods=["PUT"])
@require_auth("admin")
def update_user(user_id: int):
    user = user_store.update_user(user_id, json_payload(), g.current_user["id"])
    return jsonify({"ok": True, "message": "账号修改成功。", "user": user})


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
@require_auth("admin")
def delete_user(user_id: int):
    user_store.delete_user(user_id, g.current_user["id"])
    return jsonify({"ok": True, "message": "账号删除成功。"})


@app.route("/api/recommendations", methods=["GET"])
def public_recommendations():
    recommendations = recommendation_store.public_list(
        search=request.args.get("search", ""),
        category=request.args.get("category", "all"),
    )
    return jsonify({"ok": True, "recommendations": recommendations, "count": len(recommendations)})


@app.route("/api/recommendations/<int:recommendation_id>/image", methods=["GET"])
def recommendation_image(recommendation_id: int):
    image_data, mime_type = recommendation_store.get_image(recommendation_id)
    response = Response(image_data, mimetype=mime_type)
    response.headers["Cache-Control"] = "public, max-age=86400"
    return response


@app.route("/api/admin/recommendations", methods=["GET"])
@require_auth("admin")
def list_recommendations():
    recommendations = recommendation_store.list(
        search=request.args.get("search", ""),
        category=request.args.get("category", "all"),
        status=request.args.get("status", "all"),
    )
    return jsonify({"ok": True, "recommendations": recommendations, "count": len(recommendations)})


@app.route("/api/admin/recommendations/stats", methods=["GET"])
@require_auth("admin")
def recommendation_stats():
    return jsonify({"ok": True, "stats": recommendation_store.stats()})


@app.route("/api/admin/recommendations", methods=["POST"])
@require_auth("admin")
def create_recommendation():
    recommendation = recommendation_store.create(json_payload(), g.current_user["id"])
    return jsonify({"ok": True, "message": "推荐内容新增成功。", "recommendation": recommendation}), 201


@app.route("/api/admin/recommendations/<int:recommendation_id>", methods=["PUT"])
@require_auth("admin")
def update_recommendation(recommendation_id: int):
    recommendation = recommendation_store.update(recommendation_id, json_payload())
    return jsonify({"ok": True, "message": "推荐内容修改成功。", "recommendation": recommendation})


@app.route("/api/admin/recommendations/<int:recommendation_id>", methods=["DELETE"])
@require_auth("admin")
def delete_recommendation(recommendation_id: int):
    recommendation_store.delete(recommendation_id)
    return jsonify({"ok": True, "message": "推荐内容删除成功。"})


@app.route("/api/community/posts", methods=["GET"])
@require_auth()
def list_community_posts():
    posts = community_store.list(
        g.current_user["id"],
        search=request.args.get("search", ""),
        category=request.args.get("category", "all"),
        sort=request.args.get("sort", "latest"),
    )
    return jsonify({"ok": True, "posts": posts, "count": len(posts)})


@app.route("/api/community/posts", methods=["POST"])
@require_auth()
def create_community_post():
    post = community_store.create(json_payload(), g.current_user)
    return jsonify({"ok": True, "message": "社区帖子发布成功。", "post": post}), 201


@app.route("/api/community/posts/<int:post_id>/reactions", methods=["POST"])
@require_auth()
def react_to_community_post(post_id: int):
    post = community_store.react(post_id, g.current_user["id"], str(json_payload().get("action", "")))
    return jsonify({"ok": True, "message": "社区互动已更新。", "post": post})


@app.route("/api/community/posts/<int:post_id>/comments", methods=["POST"])
@require_auth()
def comment_on_community_post(post_id: int):
    post = community_store.add_comment(post_id, g.current_user, json_payload().get("content", ""))
    return jsonify({"ok": True, "message": "评论已发布。", "post": post}), 201


@app.route("/api/community/comments/<int:comment_id>", methods=["DELETE"])
@require_auth()
def delete_community_comment(comment_id: int):
    post = community_store.delete_comment(comment_id, g.current_user)
    return jsonify({"ok": True, "message": "评论已删除。", "post": post})


@app.route("/api/admin/community/posts", methods=["GET"])
@require_auth("admin")
def list_admin_community_posts():
    posts = community_store.list(
        g.current_user["id"],
        search=request.args.get("search", ""),
        category=request.args.get("category", "all"),
        sort=request.args.get("sort", "latest"),
    )
    return jsonify({"ok": True, "posts": posts, "count": len(posts)})


@app.route("/api/admin/community/stats", methods=["GET"])
@require_auth("admin")
def admin_community_stats():
    return jsonify({"ok": True, "stats": community_store.stats()})


@app.route("/api/admin/community/posts", methods=["POST"])
@require_auth("admin")
def create_admin_community_post():
    post = community_store.create(json_payload(), g.current_user, admin=True)
    return jsonify({"ok": True, "message": "社区帖子新增成功。", "post": post}), 201


@app.route("/api/admin/community/posts/<int:post_id>", methods=["PUT"])
@require_auth("admin")
def update_admin_community_post(post_id: int):
    post = community_store.update(post_id, json_payload(), g.current_user["id"])
    return jsonify({"ok": True, "message": "社区帖子修改成功。", "post": post})


@app.route("/api/admin/community/posts/<int:post_id>", methods=["DELETE"])
@require_auth("admin")
def delete_admin_community_post(post_id: int):
    community_store.delete(post_id)
    return jsonify({"ok": True, "message": "社区帖子删除成功。"})


@app.route("/chat", methods=["POST"])
def chat():
    if Generation is None:
        return jsonify({"success": False, "error": "后端尚未安装 dashscope 依赖。"}), 503
    if not DASHSCOPE_API_KEY:
        return jsonify({"success": False, "error": "后端尚未配置 DASHSCOPE_API_KEY。"}), 503

    payload = json_payload()
    user_message = str(payload.get("message", ""))
    if not user_message.strip():
        return jsonify({"success": False, "error": "Message is required."}), 400
    history = payload.get("history", [])
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history[-10:] if isinstance(history, list) else []:
        if isinstance(item, dict) and item.get("content"):
            messages.append({"role": item.get("role", "user"), "content": item["content"]})
    messages.append({"role": "user", "content": user_message.strip()})

    try:
        response = Generation.call(
            model="qwen-plus",
            messages=messages,
            api_key=DASHSCOPE_API_KEY,
            result_format="message",
            temperature=0.7,
            max_tokens=2000,
        )
        if response.status_code != 200:
            return jsonify({"success": False, "error": f"API错误: {response.status_code}"}), 502
        return jsonify(
            {
                "success": True,
                "reply": response.output.choices[0].message.content,
                "riskLevel": detect_risk_level(user_message),
            }
        )
    except Exception as error:
        app.logger.exception("Chat request failed")
        return jsonify({"success": False, "error": str(error)}), 500


def detect_risk_level(message: str) -> str | None:
    high_keywords = ["转账", "汇款", "验证码", "安全账户", "共享屏幕", "保证金"]
    medium_keywords = ["链接", "刷单", "兼职", "投资", "贷款", "中奖"]
    if any(keyword in message for keyword in high_keywords):
        return "high"
    if any(keyword in message for keyword in medium_keywords):
        return "medium"
    return None


@app.route("/health", methods=["GET"])
def health():
    try:
        ready = user_store.ping()
    except MySQLError:
        ready = False

    return jsonify(
        {
            "status": "ok",
            "database": "mysql",
            "ready": ready,
            "startupDatabaseError": startup_database_error,
            "dashscopeConfigured": bool(DASHSCOPE_API_KEY),
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5005, debug=True)
