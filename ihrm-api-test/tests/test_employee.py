import pytest
from utils.assert_utils import AssertUtils
from utils.data_helper import DataHelper


@pytest.mark.p0
@pytest.mark.smoke
class TestEmployeeCreate:

    def test_create_employee_success(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_employee_data()
        response = employee_service.create_employee(payload)

        AssertUtils.assert_response_code(response, 201)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("id", json_data.get("data", {}))

        employee_id = json_data["data"]["id"]
        employee_service.delete_employee(employee_id)

    def test_create_employee_with_all_fields(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_employee_data(
            name="完整字段员工",
            position="高级工程师",
            employment_date="2024-01-01",
            status=1
        )
        response = employee_service.create_employee(payload)

        AssertUtils.assert_response_code(response, 201)

        employee_id = response.json()["data"]["id"]
        employee_service.delete_employee(employee_id)

    @pytest.mark.parametrize("field,value,expect_code", [
        ("name", "", 400),
        ("department_id", 99999, 404),
        ("email", "invalid-email", 400),
        ("mobile", "123", 400),
    ])
    def test_create_employee_validation(self, field, value, expect_code, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_employee_data()
        payload[field] = value
        response = employee_service.create_employee(payload)

        AssertUtils.assert_response_code(response, expect_code)


@pytest.mark.p0
class TestEmployeeQuery:

    def test_get_employee_success(self, employee_service, test_employee):
        response = employee_service.get_employee(test_employee)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_equal(json_data["data"]["id"], test_employee)

    def test_get_employee_not_found(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = employee_service.get_employee(99999)

        AssertUtils.assert_response_code(response, 404)
        json_data = response.json()
        AssertUtils.assert_false(json_data.get("success"))

    def test_list_employees(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = employee_service.list_employees({"page": 1, "page_size": 10})

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("data", json_data)
        AssertUtils.assert_in("total", json_data)

    def test_search_employees(self, employee_service, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = employee_service.search_employees("测试")

        AssertUtils.assert_response_code(response, 200)


@pytest.mark.p0
class TestEmployeeUpdate:

    def test_update_employee_success(self, employee_service, test_employee):
        payload = {
            "name": "修改后的姓名",
            "position": "高级工程师"
        }
        response = employee_service.update_employee(test_employee, payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = employee_service.get_employee(test_employee)
        get_data = get_response.json()["data"]
        AssertUtils.assert_equal(get_data["name"], "修改后的姓名")

    def test_update_employee_not_found(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {"name": "新姓名"}
        response = employee_service.update_employee("nonexistent_id_12345", payload)

        AssertUtils.assert_response_code(response, 404)


@pytest.mark.p0
class TestEmployeeDelete:

    def test_delete_employee_success(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_employee_data()
        create_response = employee_service.create_employee(payload)
        employee_id = create_response.json()["data"]["id"]

        response = employee_service.delete_employee(employee_id)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = employee_service.get_employee(employee_id)
        AssertUtils.assert_response_code(get_response, 404)

    def test_delete_employee_not_found(self, employee_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = employee_service.delete_employee("nonexistent_id_12345")

        AssertUtils.assert_response_code(response, 404)


@pytest.mark.p1
class TestEmployeeStatus:

    def test_change_employee_status(self, employee_service, test_employee):
        response = employee_service.change_employee_status(test_employee, 0)
        AssertUtils.assert_response_code(response, 200)

        response = employee_service.change_employee_status(test_employee, 1)
        AssertUtils.assert_response_code(response, 200)


@pytest.mark.p1
class TestEmployeeProfile:

    def test_get_employee_profile(self, employee_service, test_employee):
        response = employee_service.get_employee_profile(test_employee)
        AssertUtils.assert_response_code(response, 200)

    def test_update_employee_profile(self, employee_service, test_employee):
        payload = {
            "emergency_contact": "13800138000",
            "address": "测试地址"
        }
        response = employee_service.update_employee_profile(test_employee, payload)
        AssertUtils.assert_response_code(response, 200)
