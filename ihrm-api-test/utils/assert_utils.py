from typing import Any, Dict, List, Optional


class AssertUtils:

    @staticmethod
    def assert_equal(actual: Any, expected: Any, msg: Optional[str] = None):
        assert actual == expected, msg or f"Expected {expected}, but got {actual}"

    @staticmethod
    def assert_not_equal(actual: Any, expected: Any, msg: Optional[str] = None):
        assert actual != expected, msg or f"Expected not {expected}, but got {actual}"

    @staticmethod
    def assert_true(condition: bool, msg: Optional[str] = None):
        assert condition, msg or "Expected True, but got False"

    @staticmethod
    def assert_false(condition: bool, msg: Optional[str] = None):
        assert not condition, msg or "Expected False, but got True"

    @staticmethod
    def assert_in(member: Any, container: Any, msg: Optional[str] = None):
        assert member in container, msg or f"Expected {member} in {container}"

    @staticmethod
    def assert_not_in(member: Any, container: Any, msg: Optional[str] = None):
        assert member not in container, msg or f"Expected {member} not in {container}"

    @staticmethod
    def assert_is_none(obj: Any, msg: Optional[str] = None):
        assert obj is None, msg or f"Expected None, but got {obj}"

    @staticmethod
    def assert_is_not_none(obj: Any, msg: Optional[str] = None):
        assert obj is not None, msg or "Expected not None, but got None"

    @staticmethod
    def assert_response_code(response, expected_code: int, msg: Optional[str] = None):
        actual_code = response.status_code
        assert actual_code == expected_code, msg or f"Expected status code {expected_code}, but got {actual_code}"

    @staticmethod
    def assert_response_success(response, msg: Optional[str] = None):
        AssertUtils.assert_response_code(response, 200, msg)

    @staticmethod
    def assert_json_value(response, key: str, expected_value: Any, msg: Optional[str] = None):
        try:
            json_data = response.json()
        except ValueError:
            raise AssertionError("Response is not valid JSON")
        actual_value = json_data.get(key)
        assert actual_value == expected_value, msg or f"Expected {key}={expected_value}, but got {actual_value}"

    @staticmethod
    def assert_json_contains(response, expected_keys: List[str], msg: Optional[str] = None):
        try:
            json_data = response.json()
        except ValueError:
            raise AssertionError("Response is not valid JSON")
        missing_keys = [key for key in expected_keys if key not in json_data]
        assert not missing_keys, msg or f"Missing keys in response: {missing_keys}"

    @staticmethod
    def assert_json_has_key(response, key: str, msg: Optional[str] = None):
        try:
            json_data = response.json()
        except ValueError:
            raise AssertionError("Response is not valid JSON")
        assert key in json_data, msg or f"Expected key '{key}' not found in response"

    @staticmethod
    def assert_response_time(response, max_seconds: float, msg: Optional[str] = None):
        elapsed = response.elapsed.total_seconds()
        assert elapsed <= max_seconds, msg or f"Response time {elapsed}s exceeds maximum {max_seconds}s"

    @staticmethod
    def assert_list_equal(actual: List, expected: List, msg: Optional[str] = None):
        assert len(actual) == len(expected), msg or f"List length mismatch: expected {len(expected)}, got {len(actual)}"
        for i, (a, e) in enumerate(zip(actual, expected)):
            assert a == e, msg or f"Element at index {i} mismatch: expected {e}, got {a}"

    @staticmethod
    def assert_dict_contains(actual: Dict, expected: Dict, msg: Optional[str] = None):
        missing_keys = [key for key in expected if key not in actual]
        assert not missing_keys, msg or f"Missing keys in actual dict: {missing_keys}"
        for key, expected_value in expected.items():
            actual_value = actual[key]
            assert actual_value == expected_value, msg or f"Value mismatch for key '{key}': expected {expected_value}, got {actual_value}"
