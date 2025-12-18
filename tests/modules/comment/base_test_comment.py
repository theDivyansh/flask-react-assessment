import json
import unittest
from typing import Tuple

from server import app
from modules.account.account_service import AccountService
from modules.account.internal.store.account_repository import AccountRepository
from modules.account.types import CreateAccountByUsernameAndPasswordParams, Account
from modules.comment.comment_service import CommentService
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.rest_api.comment_rest_api_server import CommentRestApiServer
from modules.comment.types import CreateCommentParams, Comment
from modules.logger.logger_manager import LoggerManager
from modules.task.internal.store.task_repository import TaskRepository
from modules.task.rest_api.task_rest_api_server import TaskRestApiServer
from modules.task.task_service import TaskService
from modules.task.types import CreateTaskParams, Task


class BaseTestComment(unittest.TestCase):
    ACCESS_TOKEN_URL = "http://127.0.0.1:8080/api/access-tokens"
    HEADERS = {"Content-Type": "application/json"}

    DEFAULT_COMMENT_CONTENT = "This is a test comment"
    DEFAULT_TASK_TITLE = "Test Task"
    DEFAULT_TASK_DESCRIPTION = "This is a test task description"
    DEFAULT_USERNAME = "testuser@example.com"
    DEFAULT_PASSWORD = "testpassword"
    DEFAULT_FIRST_NAME = "Test"
    DEFAULT_LAST_NAME = "User"

    def setUp(self) -> None:
        LoggerManager.mount_logger()
        CommentRestApiServer.create()
        TaskRestApiServer.create()

    def tearDown(self) -> None:
        CommentRepository.collection().delete_many({})
        TaskRepository.collection().delete_many({})
        AccountRepository.collection().delete_many({})

    # URL HELPER METHODS

    def get_comment_api_url(self, account_id: str, task_id: str) -> str:
        return f"http://127.0.0.1:8080/api/accounts/{account_id}/tasks/{task_id}/comments"

    def get_comment_by_id_api_url(self, account_id: str, task_id: str, comment_id: str) -> str:
        return f"http://127.0.0.1:8080/api/accounts/{account_id}/tasks/{task_id}/comments/{comment_id}"

    # ACCOUNT AND TOKEN HELPER METHODS

    def create_test_account(
        self, username: str = None, password: str = None, first_name: str = None, last_name: str = None
    ) -> Account:
        return AccountService.create_account_by_username_and_password(
            params=CreateAccountByUsernameAndPasswordParams(
                username=username or self.DEFAULT_USERNAME,
                password=password or self.DEFAULT_PASSWORD,
                first_name=first_name or self.DEFAULT_FIRST_NAME,
                last_name=last_name or self.DEFAULT_LAST_NAME,
            )
        )

    def get_access_token(self, username: str = None, password: str = None) -> str:
        with app.test_client() as client:
            response = client.post(
                self.ACCESS_TOKEN_URL,
                headers=self.HEADERS,
                data=json.dumps(
                    {"username": username or self.DEFAULT_USERNAME, "password": password or self.DEFAULT_PASSWORD}
                ),
            )
            return response.json.get("token")

    def create_account_and_get_token(self, username: str = None, password: str = None) -> Tuple[Account, str]:
        test_username = username or f"testuser_{id(self)}@example.com"
        test_password = password or self.DEFAULT_PASSWORD

        account = self.create_test_account(username=test_username, password=test_password)
        token = self.get_access_token(username=test_username, password=test_password)
        return account, token

    # TASK HELPER METHODS

    def create_test_task(self, account_id: str, title: str = None, description: str = None) -> Task:
        return TaskService.create_task(
            params=CreateTaskParams(
                account_id=account_id,
                title=title or self.DEFAULT_TASK_TITLE,
                description=description or self.DEFAULT_TASK_DESCRIPTION,
            )
        )

    def create_multiple_test_tasks(self, account_id: str, count: int) -> list[Task]:
        tasks = []
        for i in range(1, count + 1):
            task = self.create_test_task(
                account_id=account_id, title=f"Task {i}", description=f"Description {i}"
            )
            tasks.append(task)
        return tasks

    # COMMENT HELPER METHODS

    def create_test_comment(self, account_id: str, task_id: str, content: str = None) -> Comment:
        return CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content=content or self.DEFAULT_COMMENT_CONTENT,
            )
        )

    def create_multiple_test_comments(self, account_id: str, task_id: str, count: int) -> list[Comment]:
        comments = []
        for i in range(1, count + 1):
            comment = self.create_test_comment(
                account_id=account_id, task_id=task_id, content=f"Comment {i}"
            )
            comments.append(comment)
        return comments

    # REQUEST HELPER METHODS

    def make_authenticated_request(
        self,
        method: str,
        account_id: str,
        token: str,
        task_id: str = None,
        comment_id: str = None,
        data: dict = None,
        query_params: str = None,
    ):
        headers = {**self.HEADERS, "Authorization": f"Bearer {token}"}
        url = self.get_comment_api_url(account_id, task_id)

        if comment_id:
            url = self.get_comment_by_id_api_url(account_id, task_id, comment_id)

        if query_params:
            url = f"{url}?{query_params}"

        with app.test_client() as client:
            if method == "POST":
                return client.post(url, headers=headers, data=json.dumps(data) if data else None)
            elif method == "GET":
                return client.get(url, headers=headers)
            elif method == "PATCH":
                return client.patch(url, headers=headers, data=json.dumps(data) if data else None)
            elif method == "DELETE":
                return client.delete(url, headers=headers)

    def make_unauthenticated_request(
        self, method: str, account_id: str, task_id: str = None, comment_id: str = None, data: dict = None
    ):
        url = self.get_comment_api_url(account_id, task_id)

        if comment_id:
            url = self.get_comment_by_id_api_url(account_id, task_id, comment_id)

        with app.test_client() as client:
            if method == "POST":
                return client.post(url, headers=self.HEADERS, data=json.dumps(data) if data else None)
            elif method == "GET":
                return client.get(url, headers=self.HEADERS)
            elif method == "PATCH":
                return client.patch(url, headers=self.HEADERS, data=json.dumps(data) if data else None)
            elif method == "DELETE":
                return client.delete(url, headers=self.HEADERS)

    # ASSERTION HELPER METHODS

    def assert_comment_response(
        self, response_data: dict, content: str = None, account_id: str = None, task_id: str = None, expected_comment: Comment = None
    ) -> None:
        if expected_comment:
            self.assertEqual(response_data.get("id"), expected_comment.id)
            self.assertEqual(response_data.get("account_id"), expected_comment.account_id)
            self.assertEqual(response_data.get("task_id"), expected_comment.task_id)
            self.assertEqual(response_data.get("content"), expected_comment.content)
        else:
            if content:
                self.assertEqual(response_data.get("content"), content)
            if account_id:
                self.assertEqual(response_data.get("account_id"), account_id)
            if task_id:
                self.assertEqual(response_data.get("task_id"), task_id)

        self.assertIn("id", response_data)
        self.assertIn("created_at", response_data)

    def assert_pagination_response(
        self, response_data: dict, expected_items_count: int = 0, expected_total_count: int = 0, expected_page: int = 1, expected_size: int = 10
    ) -> None:
        self.assertIn("items", response_data)
        self.assertIn("pagination_params", response_data)
        self.assertIn("total_count", response_data)
        self.assertIn("total_pages", response_data)

        self.assertEqual(len(response_data["items"]), expected_items_count)
        self.assertEqual(response_data["total_count"], expected_total_count)
        self.assertEqual(response_data["pagination_params"]["page"], expected_page)
        self.assertEqual(response_data["pagination_params"]["size"], expected_size)

    def assert_error_response(self, response, status_code: int, error_code: str) -> None:
        self.assertEqual(response.status_code, status_code)
        self.assertIn("message", response.json)
        self.assertIn("code", response.json)
        self.assertEqual(response.json.get("code"), error_code)
