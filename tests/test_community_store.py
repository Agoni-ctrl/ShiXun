import os
import unittest

from backend.community_store import CommunityStore
from backend.user_store import MySQLConfig, ServiceError, UserStore


class CommunityStoreUnitTest(unittest.TestCase):
    def test_community_payload_validation(self):
        values = CommunityStore.validate_payload(
            {
                "title": "周末乡村采摘体验记录",
                "author": "田野向导",
                "category": "路线分享",
                "location": "果香采摘园",
                "excerpt": "上午采摘，午后沿着小溪散步，半天行程刚刚好。",
                "tags": ["亲子周末", "采摘"],
            }
        )
        self.assertEqual(values["category"], "路线分享")

        with self.assertRaisesRegex(ServiceError, "最多上传 6 张"):
            CommunityStore.validate_payload(
                {
                    "title": "周末乡村采摘体验记录",
                    "author": "田野向导",
                    "category": "路线分享",
                    "location": "果香采摘园",
                    "excerpt": "上午采摘，午后沿着小溪散步，半天行程刚刚好。",
                    "images": ["data:image/png;base64,a"] * 7,
                }
            )


@unittest.skipUnless(os.environ.get("MYSQL_TEST_DATABASE"), "未配置 MYSQL_TEST_DATABASE，跳过 MySQL 集成测试")
class CommunityStoreMySQLIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database = os.environ["MYSQL_TEST_DATABASE"]
        if not database.endswith("_test"):
            raise RuntimeError("MYSQL_TEST_DATABASE 必须以 _test 结尾，避免清理业务数据库。")
        base = MySQLConfig.from_env()
        cls.user_store = UserStore(
            MySQLConfig(
                host=base.host,
                port=base.port,
                user=base.user,
                password=base.password,
                database=database,
            )
        )
        cls.community_store = CommunityStore(cls.user_store)
        cls.user_store.initialize()

    def setUp(self):
        with self.user_store.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM community_post_reactions")
                cursor.execute("DELETE FROM community_comments")
                cursor.execute("DELETE FROM community_posts")
                cursor.execute("DELETE FROM recommendations")
                cursor.execute("DELETE FROM user_sessions")
                cursor.execute("DELETE FROM login_records")
                cursor.execute("DELETE FROM users")
        self.user_store.initialize()
        _, self.user = self.user_store.authenticate("traveler01", "123456", "user")
        _, self.admin = self.user_store.authenticate("admin01", "123456", "admin")

    def test_seed_community_statistics(self):
        stats = self.community_store.stats()
        self.assertEqual(stats["posts"], 4)
        self.assertEqual(stats["likes"], 269)
        self.assertEqual(len(stats["categories"]), 4)

    def test_complete_community_flow(self):
        created = self.community_store.create(
            {
                "title": "周末乡村采摘体验记录",
                "category": "路线分享",
                "location": "果香采摘园",
                "excerpt": "上午采摘，午后沿着小溪散步，半天行程刚刚好。",
                "tags": ["亲子周末", "采摘"],
            },
            self.user,
        )
        self.assertEqual(created["authorId"], self.user["id"])
        self.assertEqual(self.community_store.list(self.user["id"], search="小溪")[0]["id"], created["id"])

        liked = self.community_store.react(created["id"], self.user["id"], "like")
        self.assertTrue(liked["liked"])
        self.assertEqual(liked["likes"], 1)
        unliked = self.community_store.react(created["id"], self.user["id"], "like")
        self.assertFalse(unliked["liked"])
        self.assertEqual(unliked["likes"], 0)
        shared = self.community_store.react(created["id"], self.user["id"], "share")
        shared_again = self.community_store.react(created["id"], self.user["id"], "share")
        self.assertTrue(shared["shared"])
        self.assertEqual(shared_again["shares"], 1)

        commented = self.community_store.add_comment(created["id"], self.user, "这条路线很实用。")
        comment_id = commented["commentEntries"][0]["id"]
        self.assertEqual(commented["comments"], 1)
        without_comment = self.community_store.delete_comment(comment_id, self.user)
        self.assertEqual(without_comment["comments"], 0)

        updated = self.community_store.update(
            created["id"],
            {"title": "管理员更新后的乡村采摘体验"},
            self.admin["id"],
        )
        self.assertEqual(updated["title"], "管理员更新后的乡村采摘体验")
        self.community_store.delete(created["id"])
        self.assertEqual(self.community_store.list(self.admin["id"], search="管理员更新"), [])

    def test_comment_can_only_be_deleted_by_author_or_admin(self):
        created = self.community_store.create(
            {
                "title": "周末乡村采摘体验记录",
                "category": "路线分享",
                "location": "果香采摘园",
                "excerpt": "上午采摘，午后沿着小溪散步，半天行程刚刚好。",
            },
            self.user,
        )
        commented = self.community_store.add_comment(created["id"], self.user, "这条路线很实用。")
        comment_id = commented["commentEntries"][0]["id"]

        with self.assertRaisesRegex(ServiceError, "只能删除自己"):
            self.community_store.delete_comment(comment_id, self.admin | {"role": "user"})

        deleted = self.community_store.delete_comment(comment_id, self.admin)
        self.assertEqual(deleted["comments"], 0)


if __name__ == "__main__":
    unittest.main()
