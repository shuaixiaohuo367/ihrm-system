import pytest
from utils.assert_utils import AssertUtils
from utils.data_helper import DataHelper


@pytest.mark.p1
class TestPerformanceTemplate:

    def test_create_template_success(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {
            "name": f"考核模板_{pytest.timestamp}",
            "description": "自动化测试模板",
            "category": "quarterly",
            "max_score": 100
        }
        response = performance_service.create_template(payload)

        AssertUtils.assert_response_code(response, 201)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        template_id = json_data["data"]["id"]
        performance_service.delete_template(template_id)

    def test_get_template_success(self, performance_service, test_template):
        response = performance_service.get_template(test_template)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_equal(json_data["data"]["id"], test_template)

    def test_get_template_not_found(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = performance_service.get_template("nonexistent_id_12345")

        AssertUtils.assert_response_code(response, 404)

    def test_update_template_success(self, performance_service, test_template):
        payload = {
            "name": "修改后的模板名称",
            "description": "修改后的描述"
        }
        response = performance_service.update_template(test_template, payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = performance_service.get_template(test_template)
        get_data = get_response.json()["data"]
        AssertUtils.assert_equal(get_data["name"], "修改后的模板名称")

    def test_delete_template_success(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {
            "name": f"待删除模板_{pytest.timestamp}",
            "description": "测试删除",
            "category": "quarterly"
        }
        create_response = performance_service.create_template(payload)
        template_id = create_response.json()["data"]["id"]

        response = performance_service.delete_template(template_id)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        get_response = performance_service.get_template(template_id)
        AssertUtils.assert_response_code(get_response, 404)

    def test_list_templates(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = performance_service.list_templates({"page": 1, "page_size": 10})

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("data", json_data)

    @pytest.mark.parametrize("field,value,expect_code", [
        ("name", "", 400),
        ("category", "invalid_category", 400),
    ])
    def test_create_template_validation(self, field, value, expect_code, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = {
            "name": "测试模板",
            "description": "描述",
            "category": "quarterly"
        }
        payload[field] = value
        response = performance_service.create_template(payload)

        AssertUtils.assert_response_code(response, expect_code)


@pytest.mark.p1
class TestPerformanceReview:

    def test_submit_review_success(self, performance_service, test_template, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(
            employee_id=test_employee,
            template_id=test_template,
            score=85
        )
        response = performance_service.submit_review(payload)

        AssertUtils.assert_response_code(response, 201)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        review_id = json_data["data"]["id"]
        performance_service.delete_review(review_id)

    def test_get_review_success(self, performance_service, test_template, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(employee_id=test_employee, template_id=test_template)
        create_response = performance_service.submit_review(payload)
        review_id = create_response.json()["data"]["id"]

        response = performance_service.get_review(review_id)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_equal(json_data["data"]["id"], review_id)

        performance_service.delete_review(review_id)

    def test_update_review_success(self, performance_service, test_template, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(employee_id=test_employee, template_id=test_template)
        create_response = performance_service.submit_review(payload)
        review_id = create_response.json()["data"]["id"]

        update_payload = {
            "score": 90,
            "comments": "优秀"
        }
        response = performance_service.update_review(review_id, update_payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        performance_service.delete_review(review_id)

    def test_list_reviews(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = performance_service.list_reviews({"page": 1, "page_size": 10})

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
        AssertUtils.assert_in("data", json_data)

    @pytest.mark.parametrize("score,expect_code", [
        (150, 400),
        (-10, 400),
        (0, 400),
    ])
    def test_submit_review_score_validation(self, score, expect_code, performance_service, test_template, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(
            template_id=test_template,
            score=score
        )
        response = performance_service.submit_review(payload)

        AssertUtils.assert_response_code(response, expect_code)


@pytest.mark.p1
class TestPerformanceApproval:

    def test_approve_review(self, performance_service, test_template, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(employee_id=test_employee, template_id=test_template)
        create_response = performance_service.submit_review(payload)
        review_id = create_response.json()["data"]["id"]

        approval_payload = {
            "approve": True,
            "comments": "同意"
        }
        response = performance_service.approve_review(review_id, approval_payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        performance_service.delete_review(review_id)

    def test_reject_review(self, performance_service, test_template, test_employee, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        payload = DataHelper.generate_performance_data(employee_id=test_employee, template_id=test_template)
        create_response = performance_service.submit_review(payload)
        review_id = create_response.json()["data"]["id"]

        reject_payload = {
            "approve": False,
            "comments": "需要改进"
        }
        response = performance_service.reject_review(review_id, reject_payload)

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))

        performance_service.delete_review(review_id)


@pytest.mark.p1
class TestPerformanceStatistics:

    def test_get_statistics(self, performance_service, auth_token):
        if not auth_token:
            pytest.skip("Authentication required")

        response = performance_service.get_review_statistics({
            "start_date": "2024-01-01",
            "end_date": "2024-12-31"
        })

        AssertUtils.assert_response_code(response, 200)
        json_data = response.json()
        AssertUtils.assert_true(json_data.get("success"))
