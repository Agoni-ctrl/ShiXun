import os
import unittest

from backend.user_store import (
    MySQLConfig,
    ServiceError,
    UserStore,
    hash_password,
    verify_password,
)


class UserStoreUnitTest(unittest.TestCase):
    def test_password_hash_is_salted_and_verifiable(self):
        first = hash_password("secret123")
        second = hash_password("secret123")
        self.assertNotEqual(first, second)
        self.assertTrue(verify_password("secret123", first))
        self.assertFalse(verify_password("wrong-password", first))

    def test_mysql_database_name_is_validated(self):
        with self.assertRaises(ValueError):
            MySQLConfig(database="shixun; DROP DATABASE shixun")

    def test_user_payload_validation(self):
        values = UserStore.validate_payload(
            {"account": "traveler02", "password": "123456", "role": "user"},
            require_password=True,
        )
        self.assertEqual(values["displayName"], "traveler02")

        with self.assertRaisesRegex(ServiceError, "密码至少"):
            UserStore.validate_payload(
                {"account": "traveler02", "password": "123", "role": "user"},
                require_password=True,
            )


@unittest.skipUnless(os.environ.get("MYSQL_TEST_DATABASE"), "未配置 MYSQL_TEST_DATABASE，跳过 MySQL 集成测试")
class UserStoreMySQLIntegrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database = os.environ["MYSQL_TEST_DATABASE"]
        if not database.endswith("_test"):
            raise RuntimeError("MYSQL_TEST_DATABASE 必须以 _test 结尾，避免清理业务数据库。")
        base = MySQLConfig.from_env()
        cls.store = UserStore(
            MySQLConfig(
                host=base.host,
                port=base.port,
                user=base.user,
                password=base.password,
                database=database,
            )
        )
        cls.store.initialize()

    def setUp(self):
        with self.store.connection(commit=True) as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM community_post_reactions")
                cursor.execute("DELETE FROM community_comments")
                cursor.execute("DELETE FROM community_posts")
                cursor.execute("DELETE FROM recommendations")
                cursor.execute("DELETE FROM user_sessions")
                cursor.execute("DELETE FROM login_records")
                cursor.execute("DELETE FROM users")
        self.store.initialize()
        self.admin_token, self.admin = self.store.authenticate("admin01", "123456", "admin")

    def test_complete_user_management_flow(self):
        user = self.store.create_user(
            {
                "account": "field-guide",
                "displayName": "田野向导",
                "password": "secret123",
                "role": "user",
            }
        )
        self.assertEqual(self.store.list_users("田野", "user")[0]["id"], user["id"])
        updated = self.store.update_user(user["id"], {"displayName": "乡村向导"}, self.admin["id"])
        self.assertEqual(updated["displayName"], "乡村向导")
        self.store.delete_user(user["id"], self.admin["id"])
        self.assertEqual(self.store.list_users("field-guide"), [])

    def test_login_session_statistics_and_audit(self):
        stats = self.store.get_stats()
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["loginsToday"], 1)
        self.assertEqual(self.store.get_session_user(self.admin_token)["role"], "admin")

        with self.assertRaisesRegex(ServiceError, "不匹配"):
            self.store.authenticate("admin01", "wrong-password", "admin")
        with self.store.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT success, failure_reason FROM login_records ORDER BY id DESC LIMIT 1")
                record = cursor.fetchone()
        self.assertEqual(record["success"], 0)
        self.assertEqual(record["failure_reason"], "invalid_credentials")

    def test_current_admin_cannot_be_deleted(self):
        with self.assertRaisesRegex(ServiceError, "当前登录"):
            self.store.delete_user(self.admin["id"], self.admin["id"])


if __name__ == "__main__":
    unittest.main()
