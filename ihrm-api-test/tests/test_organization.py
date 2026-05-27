import pytest
from utils.assert_utils import AssertUtils
from utils.data_helper import DataHelper


@pytest.mark.p1
class TestDepartmentCreate:

    def test_create_department_success(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_department_data()
        response = organization_service.create_department(payload)

        AssertUtils.assert_response_code(response, 201)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        department_id = json_data["data"]["id"]
        organization_service.delete_department(department_id)

    def test_create_sub_department(self, organization_service, test_department):
        payload = DataHelper.generate_department_data(
            name="子部门",
            parent_id=test_department
        )
        response = organization_service.create_department(payload)

        AssertUtils.assert_response_code(response, 201)

        sub_dept_id = response.json()["data"]["id"]
        organization_service.delete_department(sub_dept_id)

    @pytest.mark.parametrize("field,value,expect_code", [
        ("name", "", 400),
        ("code", "", 400),
        ("parent_id", 99999, 404),
    ])
    def test_create_department_validation(self, field, value, expect_code, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_department_data()
        payload[field] = value
        response = organization_service.create_department(payload)

        AssertUtils.assert_response_code(response, expect_code)


@pytest.mark.p1
class TestDepartmentQuery:

    def test_get_department_success(self, organization_service, test_department):
        response = organization_service.get_department(test_department)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_equal(json_data["data"]["id"], test_department)

    def test_get_department_not_found(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = organization_service.get_department("nonexistent_id_12345")

        AssertUtils.assert_response_code(response, 404)

    def test_list_departments(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = organization_service.list_departments({"page": 1, "page_size": 10})

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("data", json_data)

    def test_get_organization_tree(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = organization_service.get_organization_tree()

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))


@pytest.mark.p1
class TestDepartmentUpdate:

    def test_update_department_success(self, organization_service, test_department):
        payload = {"name": "修改后的部门名称"}
        response = organization_service.update_department(test_department, payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = organization_service.get_department(test_department)
        get_data = get_response.json()["data"]
        AssertUtils.assert_equal(get_data["name"], "修改后的部门名称")

    def test_update_department_not_found(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {"name": "新名称"}
        response = organization_service.update_department("nonexistent_id_12345", payload)

        AssertUtils.assert_response_code(response, 404)


@pytest.mark.p1
class TestDepartmentDelete:

    def test_delete_department_success(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_department_data()
        create_response = organization_service.create_department(payload)
        department_id = create_response.json()["data"]["id"]

        response = organization_service.delete_department(department_id)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = organization_service.get_department(department_id)
        AssertUtils.assert_response_code(get_response, 404)

    def test_delete_department_not_found(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = organization_service.delete_department("nonexistent_id_12345")

        AssertUtils.assert_response_code(response, 404)


@pytest.mark.p1
class TestPosition:

    def test_create_position(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {
            "name": f"岗位_{pytest.timestamp}",
            "code": f"POS_{pytest.timestamp[-6:]}".upper(),
            "department_id": 1
        }
        response = organization_service.create_position(payload)

        AssertUtils.assert_response_code(response, 201)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        position_id = json_data["data"]["id"]
        organization_service.delete_position(position_id)

    def test_list_positions(self, organization_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = organization_service.list_positions({"page": 1, "page_size": 10})

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))


@pytest.mark.p1
class TestDepartmentEmployees:

    def test_get_department_employees(self, organization_service, test_department):
        response = organization_service.get_department_employees(test_department)
        AssertUtils.assert_response_code(response, 200)
