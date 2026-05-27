import os
import sys
import pytest
import yaml
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.request_client import RequestClient, get_client, reset_client
from utils.logger import get_logger
from services.login_service import LoginService
from services.employee_service import EmployeeService
from services.org_service import OrganizationService
from services.performance_service import PerformanceService

logger = get_logger(__name__)


def load_yaml_data(file_name: str) -> dict:
    data_path = Path(__file__).parent.parent / "data" / file_name
    with open(data_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def client():
    logger.info("Creating session-level HTTP client")
    _client = get_client()
    yield _client
    logger.info("Closing session-level HTTP client")


@pytest.fixture(scope="session")
def auth_token(client):
    logger.info("Performing login to get auth token")
    login_service = LoginService(client)
    test_user = os.getenv("IHRM_TEST_USER", "admin")
    test_password = os.getenv("IHRM_TEST_PASSWORD", "admin123")

    try:
        response = login_service.login(test_user, test_password)
        if response.status_code == 200:
            token = response.json().get("data", {}).get("token")
            if token:
                client.set_token(token)
                logger.info("Successfully obtained auth token")
                return token
        logger.warning(f"Login failed with status {response.status_code}")
        return None
    except Exception as e:
        logger.error(f"Login error: {e}")
        return None


@pytest.fixture(scope="function")
def employee_service(client):
    return EmployeeService(client)


@pytest.fixture(scope="function")
def organization_service(client):
    return OrganizationService(client)


@pytest.fixture(scope="function")
def performance_service(client):
    return PerformanceService(client)


@pytest.fixture(scope="function")
def login_service(client):
    return LoginService(client)


@pytest.fixture(scope="function")
def test_employee(client, employee_service, auth_token):
    if not auth_token:
        pytest.skip("Authentication required")

    employee_data = {
        "name": f"测试员工_{pytest.timestamp}",
        "mobile": f"138{pytest.timestamp[-8:]}",
        "email": f"test_{pytest.timestamp}@test.com",
        "department_id": 1,
        "position": "测试工程师"
    }

    response = employee_service.create_employee(employee_data)
    if response.status_code == 201:
        employee_id = response.json().get("data", {}).get("id")
        yield employee_id
        try:
            employee_service.delete_employee(employee_id)
        except Exception as e:
            logger.warning(f"Failed to cleanup test employee {employee_id}: {e}")
    else:
        pytest.fail(f"Failed to create test employee: {response.text}")


@pytest.fixture(scope="function")
def test_department(client, organization_service, auth_token):
    if not auth_token:
        pytest.skip("Authentication required")

    department_data = {
        "name": f"测试部门_{pytest.timestamp}",
        "code": f"TEST_{pytest.timestamp[-6:]}".upper()
    }

    response = organization_service.create_department(department_data)
    if response.status_code == 201:
        department_id = response.json().get("data", {}).get("id")
        yield department_id
        try:
            organization_service.delete_department(department_id)
        except Exception as e:
            logger.warning(f"Failed to cleanup test department {department_id}: {e}")
    else:
        pytest.fail(f"Failed to create test department: {response.text}")


@pytest.fixture(scope="function")
def test_template(client, performance_service, auth_token):
    if not auth_token:
        pytest.skip("Authentication required")

    template_data = {
        "name": f"测试模板_{pytest.timestamp}",
        "description": "自动化测试模板",
        "category": "quarterly",
        "max_score": 100
    }

    response = performance_service.create_template(template_data)
    if response.status_code == 201:
        template_id = response.json().get("data", {}).get("id")
        yield template_id
        try:
            performance_service.delete_template(template_id)
        except Exception as e:
            logger.warning(f"Failed to cleanup test template {template_id}: {e}")
    else:
        pytest.fail(f"Failed to create test template: {response.text}")


@pytest.fixture(scope="function")
def login_data():
    return load_yaml_data("login_data.yaml")


@pytest.fixture(scope="function")
def employee_data():
    return load_yaml_data("employee_data.yaml")


@pytest.fixture(scope="function")
def organization_data():
    return load_yaml_data("organization_data.yaml")


@pytest.fixture(scope="function")
def performance_data():
    return load_yaml_data("performance_data.yaml")


@pytest.fixture(scope="session", autouse=True)
def setup_timestamp():
    import time
    pytest.timestamp = str(int(time.time() * 1000))


@pytest.fixture(scope="function")
def cleanup_list():
    cleanup_functions = []

    def register_cleanup(func, *args, **kwargs):
        cleanup_functions.append((func, args, kwargs))

    yield register_cleanup

    for func, args, kwargs in reversed(cleanup_functions):
        try:
            func(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Cleanup failed: {e}")


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "smoke: mark test as smoke test"
    )
    config.addinivalue_line(
        "markers", "regression: mark test as regression test"
    )
    config.addinivalue_line(
        "markers", "p0: mark test as P0 priority"
    )
    config.addinivalue_line(
        "markers", "p1: mark test as P1 priority"
    )


def pytest_collection_modifyitems(config, items):
    for item in items:
        if "smoke" not in item.keywords and "regression" not in item.keywords:
            item.add_marker(pytest.mark.regression)
