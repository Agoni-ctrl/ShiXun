import os
import unittest

from backend.recommendation_store import RecommendationStore
from backend.user_store import MySQLConfig, ServiceError, UserStore

TEST_IMAGE = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="


class RecommendationStoreUnitTest(unittest.TestCase):
    def test_recommendation_payload_validation(self):
        values = RecommendationStore.validate_payload(
            {
                "title": "周末乡村采摘体验推荐",
                "category": "路线分享",
                "location": "果香采摘园",
                "excerpt": "适合亲子家庭安排半日采摘和溪边休息。",
                "heat": 88,
                "status": "推荐中",
            }
        )
        self.assertEqual(values["heat"], 88)

        with self.assertRaisesRegex(ServiceError, "请上传推荐图片"):
            RecommendationStore.validate_payload(
                {
                    "title": "周末乡村采摘体验推荐",
                    "category": "路线分享",
                    "location": "果香采摘园",
                    "excerpt": "适合亲子家庭安排半日采摘和溪边休息。",
                    "heat": 88,
                    "status": "推荐中",
                },
                require_image=True,
            )

        with self.assertRaisesRegex(ServiceError, "推荐状态无效"):
            RecommendationStore.validate_payload(
                {
                    "title": "周末乡村采摘体验推荐",
                    "category": "路线分享",
                    "location": "果香采摘园",
                    "excerpt": "适合亲子家庭安排半日采摘和溪边休息。",
                    "heat": 88,
                    "status": "未知状态",
                }
            )


@unittest.skipUnless(os.environ.get("MYSQL_TEST_DATABASE"), "未配置 MYSQL_TEST_DATABASE，跳过 MySQL 集成测试")
class RecommendationStoreMySQLIntegrationTest(unittest.TestCase):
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
        cls.recommendation_store = RecommendationStore(cls.user_store)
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
        _, self.admin = self.user_store.authenticate("admin01", "123456", "admin")

    def test_seed_recommendation_statistics(self):
        stats = self.recommendation_store.stats()
        self.assertEqual(stats["total"], 4)
        self.assertEqual(stats["active"], 3)
        self.assertEqual(len(stats["categories"]), 4)

    def test_complete_recommendation_management_flow(self):
        created = self.recommendation_store.create(
            {
                "title": "周末乡村采摘体验推荐",
                "category": "路线分享",
                "location": "果香采摘园",
                "excerpt": "适合亲子家庭安排半日采摘和溪边休息。",
                "heat": 88,
                "status": "待调整",
                "imageData": TEST_IMAGE,
            },
            self.admin["id"],
        )
        found = self.recommendation_store.list(search="亲子", category="路线分享")
        self.assertEqual(found[0]["id"], created["id"])
        self.assertTrue(found[0]["hasImage"])
        with self.user_store.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT image_path FROM recommendations WHERE id = %s", (created["id"],))
                stored_image_path = cursor.fetchone()["image_path"]
        self.assertTrue(stored_image_path.startswith("uploads/recommendations/"))
        self.assertTrue((self.recommendation_store.project_root / stored_image_path).is_file())
        image_data, image_mime = self.recommendation_store.get_image(created["id"])
        self.assertGreater(len(image_data), 0)
        self.assertEqual(image_mime, "image/png")

        updated = self.recommendation_store.update(
            created["id"],
            {"status": "推荐中", "heat": 120},
        )
        self.assertEqual(updated["status"], "推荐中")
        self.assertEqual(updated["heat"], 120)
        self.assertEqual(len(self.recommendation_store.public_list(search="乡村采摘")), 1)

        self.recommendation_store.delete(created["id"])
        self.assertFalse((self.recommendation_store.project_root / stored_image_path).exists())
        self.assertEqual(self.recommendation_store.list(search="周末乡村采摘体验推荐"), [])


if __name__ == "__main__":
    unittest.main()
