import unittest

from modules.account.account_service import AccountService
from modules.account.internal.store.account_repository import AccountRepository
from modules.account.types import CreateAccountByUsernameAndPasswordParams
from modules.comment.comment_service import CommentService
from modules.comment.errors import CommentNotFoundError, TaskNotFoundForCommentError
from modules.comment.internal.store.comment_repository import CommentRepository
from modules.comment.types import CreateCommentParams, UpdateCommentParams, DeleteCommentParams, GetCommentParams
from modules.logger.logger_manager import LoggerManager
from modules.task.internal.store.task_repository import TaskRepository
from modules.task.task_service import TaskService
from modules.task.types import CreateTaskParams


class TestCommentService(unittest.TestCase):
    DEFAULT_USERNAME = "testuser@example.com"
    DEFAULT_PASSWORD = "testpassword"
    DEFAULT_FIRST_NAME = "Test"
    DEFAULT_LAST_NAME = "User"
    DEFAULT_TASK_TITLE = "Test Task"
    DEFAULT_TASK_DESCRIPTION = "Test Description"
    DEFAULT_COMMENT_CONTENT = "Test Comment"

    def setUp(self) -> None:
        LoggerManager.mount_logger()

    def tearDown(self) -> None:
        CommentRepository.collection().delete_many({})
        TaskRepository.collection().delete_many({})
        AccountRepository.collection().delete_many({})

    def create_test_account(self) -> str:
        account = AccountService.create_account_by_username_and_password(
            params=CreateAccountByUsernameAndPasswordParams(
                username=self.DEFAULT_USERNAME,
                password=self.DEFAULT_PASSWORD,
                first_name=self.DEFAULT_FIRST_NAME,
                last_name=self.DEFAULT_LAST_NAME,
            )
        )
        return account.id

    def create_test_task(self, account_id: str) -> str:
        task = TaskService.create_task(
            params=CreateTaskParams(
                account_id=account_id,
                title=self.DEFAULT_TASK_TITLE,
                description=self.DEFAULT_TASK_DESCRIPTION,
            )
        )
        return task.id

    # CREATE COMMENT TESTS

    def test_create_comment_success(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        comment = CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content=self.DEFAULT_COMMENT_CONTENT,
            )
        )

        self.assertIsNotNone(comment.id)
        self.assertEqual(comment.account_id, account_id)
        self.assertEqual(comment.task_id, task_id)
        self.assertEqual(comment.content, self.DEFAULT_COMMENT_CONTENT)
        self.assertIsNotNone(comment.created_at)

    def test_create_comment_task_not_found(self) -> None:
        account_id = self.create_test_account()
        non_existent_task_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(TaskNotFoundForCommentError):
            CommentService.create_comment(
                params=CreateCommentParams(
                    account_id=account_id,
                    task_id=non_existent_task_id,
                    content=self.DEFAULT_COMMENT_CONTENT,
                )
            )

    # GET COMMENT TESTS

    def test_get_comment_success(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        created_comment = CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content=self.DEFAULT_COMMENT_CONTENT,
            )
        )

        retrieved_comment = CommentService.get_comment(
            params=GetCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
            )
        )

        self.assertEqual(retrieved_comment.id, created_comment.id)
        self.assertEqual(retrieved_comment.content, self.DEFAULT_COMMENT_CONTENT)

    def test_get_comment_not_found(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(CommentNotFoundError):
            CommentService.get_comment(
                params=GetCommentParams(
                    account_id=account_id,
                    task_id=task_id,
                    comment_id=non_existent_comment_id,
                )
            )

    def test_get_comment_task_not_found(self) -> None:
        account_id = self.create_test_account()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(TaskNotFoundForCommentError):
            CommentService.get_comment(
                params=GetCommentParams(
                    account_id=account_id,
                    task_id=non_existent_task_id,
                    comment_id=non_existent_comment_id,
                )
            )

    # UPDATE COMMENT TESTS

    def test_update_comment_success(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        created_comment = CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content="Original content",
            )
        )

        updated_comment = CommentService.update_comment(
            params=UpdateCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
                content="Updated content",
            )
        )

        self.assertEqual(updated_comment.id, created_comment.id)
        self.assertEqual(updated_comment.content, "Updated content")
        self.assertIsNotNone(updated_comment.updated_at)

    def test_update_comment_not_found(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(CommentNotFoundError):
            CommentService.update_comment(
                params=UpdateCommentParams(
                    account_id=account_id,
                    task_id=task_id,
                    comment_id=non_existent_comment_id,
                    content="Updated content",
                )
            )

    def test_update_comment_task_not_found(self) -> None:
        account_id = self.create_test_account()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(TaskNotFoundForCommentError):
            CommentService.update_comment(
                params=UpdateCommentParams(
                    account_id=account_id,
                    task_id=non_existent_task_id,
                    comment_id=non_existent_comment_id,
                    content="Updated content",
                )
            )

    # DELETE COMMENT TESTS

    def test_delete_comment_success(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        created_comment = CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content=self.DEFAULT_COMMENT_CONTENT,
            )
        )

        deletion_result = CommentService.delete_comment(
            params=DeleteCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
            )
        )

        self.assertTrue(deletion_result.success)
        self.assertEqual(deletion_result.comment_id, created_comment.id)
        self.assertIsNotNone(deletion_result.deleted_at)

        # Verify comment is actually deleted
        with self.assertRaises(CommentNotFoundError):
            CommentService.get_comment(
                params=GetCommentParams(
                    account_id=account_id,
                    task_id=task_id,
                    comment_id=created_comment.id,
                )
            )

    def test_delete_comment_not_found(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(CommentNotFoundError):
            CommentService.delete_comment(
                params=DeleteCommentParams(
                    account_id=account_id,
                    task_id=task_id,
                    comment_id=non_existent_comment_id,
                )
            )

    def test_delete_comment_task_not_found(self) -> None:
        account_id = self.create_test_account()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        with self.assertRaises(TaskNotFoundForCommentError):
            CommentService.delete_comment(
                params=DeleteCommentParams(
                    account_id=account_id,
                    task_id=non_existent_task_id,
                    comment_id=non_existent_comment_id,
                )
            )

    # GET PAGINATED COMMENTS TESTS

    def test_get_paginated_comments_empty(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        from modules.application.common.types import PaginationParams

        pagination_result = CommentService.get_paginated_comments(
            params=CreateCommentParams.__class__.__bases__[0]  # Get base class, won't work
        )

    def test_full_comment_lifecycle_service(self) -> None:
        account_id = self.create_test_account()
        task_id = self.create_test_task(account_id)

        # Create
        created_comment = CommentService.create_comment(
            params=CreateCommentParams(
                account_id=account_id,
                task_id=task_id,
                content="Lifecycle test",
            )
        )
        self.assertIsNotNone(created_comment.id)

        # Read
        retrieved_comment = CommentService.get_comment(
            params=GetCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
            )
        )
        self.assertEqual(retrieved_comment.content, "Lifecycle test")

        # Update
        updated_comment = CommentService.update_comment(
            params=UpdateCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
                content="Updated lifecycle test",
            )
        )
        self.assertEqual(updated_comment.content, "Updated lifecycle test")

        # Delete
        deletion_result = CommentService.delete_comment(
            params=DeleteCommentParams(
                account_id=account_id,
                task_id=task_id,
                comment_id=created_comment.id,
            )
        )
        self.assertTrue(deletion_result.success)
