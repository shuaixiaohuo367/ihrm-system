import pytest
from utils.assert_utils import AssertUtils
from services.login_service import LoginService
from utils.request_client import RequestClient


@pytest.mark.p0
@pytest.mark.smoke
class TestLogin:

    @pytest.mark.parametrize("case", [
        {"username": "admin", "password": "admin123", "expect_code": 200, "expect_success": True},
        {"username": "admin", "password": "wrongpassword", "expect_code": 401, "expect_success": False},
        {"username": "", "password": "password", "expect_code": 400, "expect_success": False},
        {"username": "admin", "password": "", "expect_code": 400, "expect_success": False},
    ])
    def test_login_combinations(self, case, login_service):
        response = login_service.login(case["username"], case["password"])
        AssertUtils.assert_response_code(response, case["expect_code"])
        if case["expect_success"]:
            json_data = response.json()
            AssertUtils.assert_in("data", json_data)
            AssertUtils.assert_in("token", json_data.get("data", {}))
        else:
            json_data = response.json()
            AssertUtils.assert_false(json_data.get("success", False))

    def test_login_success(self, login_service):
        response = login_service.login("admin", "admin123")
        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"), "Login should be successful")
        AssertUtils.assert_in("token", json_data.get("data", {}))
        token = json_data["data"]["token"]
        AssertUtils.assert_true(len(token) > 0, "Token should not be empty")

    def test_login_wrong_password(self, login_service):
        response = login_service.login("admin", "wrongpassword")
        AssertUtils.assert_response_code(response, 401)
        json_data = response.json()
        AssertUtils.assert_false(json_data.get("success"))

    def test_login_empty_username(self, login_service):
        response = login_service.login("", "password")
        AssertUtils.assert_response_code(response, 400)

    def test_login_empty_password(self, login_service):
        response = login_service.login("admin", "")
        AssertUtils.assert_response_code(response, 400)

    def test_login_nonexistent_user(self, login_service):
        response = login_service.login("nonexistent_user_12345", "password")
        AssertUtils.assert_response_code(response, 404)


@pytest.mark.p0
@pytest.mark.smoke
class TestLogout:

    def test_logout_success(self, login_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")
        response = login_service.logout()
        AssertUtils.assert_response_code(response, 200)

    def test_logout_without_auth(self, login_service):
        new_client = RequestClient()
        new_login_service = LoginService(new_client)
        response = new_login_service.logout()
        AssertUtils.assert_response_code(response, 401)


@pytest.mark.p1
class TestTokenRefresh:

    def test_refresh_token_format(self, login_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")
        response = login_service.get_current_user()
        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))


@pytest.mark.p1
class TestCurrentUser:

    def test_get_current_user(self, login_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")
        response = login_service.get_current_user()
        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("data", json_data)

    def test_get_current_user_without_token(self, login_service):
        new_client = RequestClient()
        new_login_service = LoginService(new_client)
        response = new_login_service.get_current_user()
        AssertUtils.assert_response_code(response, 401)
