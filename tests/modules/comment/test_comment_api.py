from server import app

from modules.authentication.types import AccessTokenErrorCode
from modules.comment.types import CommentErrorCode
from tests.modules.comment.base_test_comment import BaseTestComment


class TestCommentApi(BaseTestComment):

    # CREATE COMMENT TESTS

    def test_create_comment_success(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        comment_data = {"content": self.DEFAULT_COMMENT_CONTENT}

        response = self.make_authenticated_request("POST", account.id, token, task_id=task.id, data=comment_data)

        assert response.status_code == 201
        assert response.json is not None
        self.assert_comment_response(
            response.json,
            content=self.DEFAULT_COMMENT_CONTENT,
            account_id=account.id,
            task_id=task.id,
        )

    def test_create_comment_missing_content(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        comment_data = {}

        response = self.make_authenticated_request("POST", account.id, token, task_id=task.id, data=comment_data)

        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Content is required" in response.json.get("message")

    def test_create_comment_empty_body(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        response = self.make_authenticated_request("POST", account.id, token, task_id=task.id, data=None)

        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Request body is required" in response.json.get("message")

    def test_create_comment_task_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        comment_data = {"content": self.DEFAULT_COMMENT_CONTENT}

        response = self.make_authenticated_request(
            "POST", account.id, token, task_id=non_existent_task_id, data=comment_data
        )

        self.assert_error_response(response, 404, CommentErrorCode.TASK_NOT_FOUND)

    def test_create_comment_no_auth(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        comment_data = {"content": self.DEFAULT_COMMENT_CONTENT}

        response = self.make_unauthenticated_request("POST", account.id, task_id=task.id, data=comment_data)

        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_create_comment_invalid_token(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        invalid_token = "invalid_token"
        comment_data = {"content": self.DEFAULT_COMMENT_CONTENT}

        response = self.make_authenticated_request("POST", account.id, invalid_token, task_id=task.id, data=comment_data)

        self.assert_error_response(response, 401, AccessTokenErrorCode.ACCESS_TOKEN_INVALID)

    # GET ALL COMMENTS TESTS

    def test_get_all_comments_empty(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        response = self.make_authenticated_request("GET", account.id, token, task_id=task.id)

        assert response.status_code == 200
        self.assert_pagination_response(response.json, expected_items_count=0, expected_total_count=0)

    def test_get_all_comments_with_comments(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        comments = self.create_multiple_test_comments(account_id=account.id, task_id=task.id, count=3)

        response = self.make_authenticated_request("GET", account.id, token, task_id=task.id)

        assert response.status_code == 200
        self.assert_pagination_response(response.json, expected_items_count=3, expected_total_count=3)

        assert response.json["items"][0]["content"] == "Comment 3"
        assert response.json["items"][1]["content"] == "Comment 2"
        assert response.json["items"][2]["content"] == "Comment 1"

    def test_get_all_comments_with_pagination(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        self.create_multiple_test_comments(account_id=account.id, task_id=task.id, count=5)

        response1 = self.make_authenticated_request("GET", account.id, token, task_id=task.id, query_params="page=1&size=2")
        response2 = self.make_authenticated_request("GET", account.id, token, task_id=task.id, query_params="page=2&size=2")

        assert response1.status_code == 200
        self.assert_pagination_response(
            response1.json, expected_items_count=2, expected_total_count=5, expected_page=1, expected_size=2
        )

        assert response2.status_code == 200
        self.assert_pagination_response(
            response2.json, expected_items_count=2, expected_total_count=5, expected_page=2, expected_size=2
        )

        assert response1.json["items"][0]["id"] != response2.json["items"][0]["id"]

    def test_get_all_comments_task_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_task_id = "507f1f77bcf86cd799439011"

        response = self.make_authenticated_request("GET", account.id, token, task_id=non_existent_task_id)

        self.assert_error_response(response, 404, CommentErrorCode.TASK_NOT_FOUND)

    def test_get_all_comments_no_auth(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        response = self.make_unauthenticated_request("GET", account.id, task_id=task.id)

        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_get_all_comments_invalid_pagination(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        response = self.make_authenticated_request("GET", account.id, token, task_id=task.id, query_params="page=0&size=10")

        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Page must be greater than 0" in response.json.get("message")

    # GET SPECIFIC COMMENT TESTS

    def test_get_specific_comment_success(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)

        response = self.make_authenticated_request("GET", account.id, token, task_id=task.id, comment_id=created_comment.id)

        assert response.status_code == 200
        self.assert_comment_response(response.json, expected_comment=created_comment)

    def test_get_specific_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_authenticated_request(
            "GET", account.id, token, task_id=task.id, comment_id=non_existent_comment_id
        )

        self.assert_error_response(response, 404, CommentErrorCode.NOT_FOUND)

    def test_get_specific_comment_task_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_authenticated_request(
            "GET", account.id, token, task_id=non_existent_task_id, comment_id=non_existent_comment_id
        )

        self.assert_error_response(response, 404, CommentErrorCode.TASK_NOT_FOUND)

    def test_get_specific_comment_no_auth(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        fake_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_unauthenticated_request("GET", account.id, task_id=task.id, comment_id=fake_comment_id)

        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    # UPDATE COMMENT TESTS

    def test_update_comment_success(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(
            account_id=account.id, task_id=task.id, content="Original Content"
        )
        update_data = {"content": "Updated Content"}

        response = self.make_authenticated_request(
            "PATCH", account.id, token, task_id=task.id, comment_id=created_comment.id, data=update_data
        )

        assert response.status_code == 200
        assert response.json.get("content") == "Updated Content"
        assert response.json.get("id") == created_comment.id
        self.assertIsNotNone(response.json.get("updated_at"))

    def test_update_comment_missing_content(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)
        update_data = {}

        response = self.make_authenticated_request(
            "PATCH", account.id, token, task_id=task.id, comment_id=created_comment.id, data=update_data
        )

        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Content is required" in response.json.get("message")

    def test_update_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"
        update_data = {"content": "Updated Content"}

        response = self.make_authenticated_request(
            "PATCH", account.id, token, task_id=task.id, comment_id=non_existent_comment_id, data=update_data
        )

        self.assert_error_response(response, 404, CommentErrorCode.NOT_FOUND)

    def test_update_comment_task_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"
        update_data = {"content": "Updated Content"}

        response = self.make_authenticated_request(
            "PATCH", account.id, token, task_id=non_existent_task_id, comment_id=non_existent_comment_id, data=update_data
        )

        self.assert_error_response(response, 404, CommentErrorCode.TASK_NOT_FOUND)

    def test_update_comment_no_auth(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        fake_comment_id = "507f1f77bcf86cd799439011"
        update_data = {"content": "Updated Content"}

        response = self.make_unauthenticated_request(
            "PATCH", account.id, task_id=task.id, comment_id=fake_comment_id, data=update_data
        )

        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    # DELETE COMMENT TESTS

    def test_delete_comment_success(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)

        response = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=task.id, comment_id=created_comment.id
        )

        assert response.status_code == 200
        assert response.json.get("success") is True
        assert response.json.get("comment_id") == created_comment.id
        self.assertIsNotNone(response.json.get("deleted_at"))

    def test_delete_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=task.id, comment_id=non_existent_comment_id
        )

        self.assert_error_response(response, 404, CommentErrorCode.NOT_FOUND)

    def test_delete_comment_task_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_task_id = "507f1f77bcf86cd799439011"
        non_existent_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=non_existent_task_id, comment_id=non_existent_comment_id
        )

        self.assert_error_response(response, 404, CommentErrorCode.TASK_NOT_FOUND)

    def test_delete_comment_no_auth(self) -> None:
        account, _ = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        fake_comment_id = "507f1f77bcf86cd799439011"

        response = self.make_unauthenticated_request(
            "DELETE", account.id, task_id=task.id, comment_id=fake_comment_id
        )

        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_delete_comment_twice(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)

        # Delete once - should succeed
        response1 = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=task.id, comment_id=created_comment.id
        )
        assert response1.status_code == 200

        # Delete again - should fail
        response2 = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=task.id, comment_id=created_comment.id
        )
        self.assert_error_response(response2, 404, CommentErrorCode.NOT_FOUND)

    # INTEGRATION TESTS

    def test_create_multiple_comments_on_same_task(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        for i in range(1, 4):
            comment_data = {"content": f"Comment {i}"}
            response = self.make_authenticated_request("POST", account.id, token, task_id=task.id, data=comment_data)
            assert response.status_code == 201

        # Get all comments
        response = self.make_authenticated_request("GET", account.id, token, task_id=task.id)
        assert response.status_code == 200
        self.assert_pagination_response(response.json, expected_items_count=3, expected_total_count=3)

    def test_comments_isolated_by_task(self) -> None:
        account, token = self.create_account_and_get_token()
        task1 = self.create_test_task(account_id=account.id, title="Task 1")
        task2 = self.create_test_task(account_id=account.id, title="Task 2")

        # Create comments for task1
        self.create_multiple_test_comments(account_id=account.id, task_id=task1.id, count=2)
        # Create comments for task2
        self.create_multiple_test_comments(account_id=account.id, task_id=task2.id, count=3)

        # Get comments for task1 - should only have 2
        response1 = self.make_authenticated_request("GET", account.id, token, task_id=task1.id)
        self.assert_pagination_response(response1.json, expected_items_count=2, expected_total_count=2)

        # Get comments for task2 - should only have 3
        response2 = self.make_authenticated_request("GET", account.id, token, task_id=task2.id)
        self.assert_pagination_response(response2.json, expected_items_count=3, expected_total_count=3)

    def test_full_comment_lifecycle(self) -> None:
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)

        # Create comment
        create_data = {"content": "Original comment"}
        create_response = self.make_authenticated_request("POST", account.id, token, task_id=task.id, data=create_data)
        assert create_response.status_code == 201
        comment_id = create_response.json.get("id")

        # Get comment
        get_response = self.make_authenticated_request("GET", account.id, token, task_id=task.id, comment_id=comment_id)
        assert get_response.status_code == 200
        assert get_response.json.get("content") == "Original comment"

        # Update comment
        update_data = {"content": "Updated comment"}
        update_response = self.make_authenticated_request(
            "PATCH", account.id, token, task_id=task.id, comment_id=comment_id, data=update_data
        )
        assert update_response.status_code == 200
        assert update_response.json.get("content") == "Updated comment"

        # Delete comment
        delete_response = self.make_authenticated_request(
            "DELETE", account.id, token, task_id=task.id, comment_id=comment_id
        )
        assert delete_response.status_code == 200
        assert delete_response.json.get("success") is True

        # Verify comment is deleted
        get_deleted_response = self.make_authenticated_request(
            "GET", account.id, token, task_id=task.id, comment_id=comment_id
        )
        self.assert_error_response(get_deleted_response, 404, CommentErrorCode.NOT_FOUND)
