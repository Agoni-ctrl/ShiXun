# ShiXun

Vue 3 + Flask + MySQL 的乡村旅游智慧推荐平台。前端不直接访问数据库，也不保存账号密码。

## 数据库设计

- `users`：账号、昵称、角色、密码哈希、创建/更新时间、最近登录时间、累计登录次数。
- `login_records`：成功或失败的登录记录、来源 IP、User-Agent 和失败原因。删除用户后仍保留审计记录。
- `user_sessions`：会话令牌的 SHA-256 摘要、有效期、最后访问时间和撤销时间，原始令牌只返回给登录端。
- `recommendations`：推荐标题、分类、地点、摘要、服务器图片相对路径、热度、推荐状态、创建管理员和时间戳。上传文件保存在 `uploads/recommendations/`。
- `community_posts`：社区帖子、作者快照、分类、地点、图片、标签、互动汇总和时间戳。
- `community_comments`：帖子评论及其发布用户，帖子删除时评论会一并删除。
- `community_post_reactions`：每个用户对帖子的点赞、收藏和分享状态，用于防止重复计数。

表结构和索引见 `backend/schema.sql`。后端首次启动时会自动创建数据库与数据表，并初始化以下演示账号：

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 用户 | `traveler01` | `123456` |
| 管理员 | `admin01` | `123456` |

## MySQL 配置

需要 MySQL 8.0+。默认连接配置如下，也可以通过环境变量覆盖：

```sh
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD='你的密码'
export MYSQL_DATABASE=shixun
```

连接用户需要具备创建数据库、建表和数据读写权限。配置模板见 `.env.example`，项目不会自动读取 `.env` 文件，启动前应把变量导入当前终端。

## 本地启动

需要 Node.js 22.18+ 和 Python 3.10+。

```sh
npm install
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

分别启动后端和前端：

```sh
npm run server
npm run dev
```

前端默认通过 Vite 代理访问 `http://127.0.0.1:5005`。AI 对话还需要设置 `DASHSCOPE_API_KEY`，用户、推荐和社区管理不依赖该配置。

## 查看数据库

```sh
mysql -h 127.0.0.1 -P 3306 -u root -p shixun
```

```sql
SHOW TABLES;
SELECT id, account, display_name, role, created_at, last_login_at, login_count FROM users;
SELECT * FROM login_records ORDER BY logged_at DESC;
SELECT id, title, category, location, heat, status, updated_at FROM recommendations ORDER BY updated_at DESC;
SELECT id, title, image_path FROM recommendations ORDER BY id;
SELECT id, author_name, title, category, likes_count, comments_count, shares_count FROM community_posts ORDER BY updated_at DESC;
SELECT id, post_id, author_name, content, created_at FROM community_comments ORDER BY created_at DESC;
SELECT * FROM community_post_reactions ORDER BY updated_at DESC;
```

## 验证

```sh
python3 -m unittest discover -s tests
MYSQL_TEST_DATABASE=shixun_test python3 -m unittest discover -s tests
npm run build
```
