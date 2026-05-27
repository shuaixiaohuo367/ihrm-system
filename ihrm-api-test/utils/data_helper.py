import random
import string
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List


class DataHelper:

    @staticmethod
    def generate_random_string(length: int = 10) -> str:
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    @staticmethod
    def generate_random_email(domain: str = "test.com") -> str:
        username = DataHelper.generate_random_string(8)
        return f"{username}@{domain}"

    @staticmethod
    def generate_random_phone(prefix: str = "1") -> str:
        return prefix + ''.join(random.choices(string.digits, k=10))

    @staticmethod
    def generate_random_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    def generate_random_number(min_val: int = 1, max_val: int = 100) -> int:
        return random.randint(min_val, max_val)

    @staticmethod
    def generate_employee_data(**overrides) -> Dict[str, Any]:
        default_data = {
            "name": f"员工_{DataHelper.generate_random_string(6)}",
            "mobile": DataHelper.generate_random_phone(),
            "email": DataHelper.generate_random_email(),
            "department_id": 1,
            "position": random.choice(["工程师", "产品经理", "设计师", "测试工程师"]),
            "employment_date": (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d"),
            "status": random.choice([1, 2])
        }
        default_data.update(overrides)
        return default_data

    @staticmethod
    def generate_department_data(**overrides) -> Dict[str, Any]:
        default_data = {
            "name": f"部门_{DataHelper.generate_random_string(6)}",
            "parent_id": None,
            "code": f"DEPT_{DataHelper.generate_random_string(4).upper()}"
        }
        default_data.update(overrides)
        return default_data

    @staticmethod
    def generate_performance_data(**overrides) -> Dict[str, Any]:
        default_data = {
            "employee_id": "",
            "template_id": 1,
            "score": random.randint(60, 100),
            "comments": f"评估意见_{DataHelper.generate_random_string(10)}",
            "review_date": datetime.now().strftime("%Y-%m-%d")
        }
        default_data.update(overrides)
        return default_data

    @staticmethod
    def generate_batch_data(count: int, data_template: Dict[str, Any]) -> List[Dict[str, Any]]:
        batch_data = []
        for i in range(count):
            item = data_template.copy()
            if "name" in item:
                item["name"] = f"{item['name']}_{i+1}"
            if "code" in item:
                item["code"] = f"{item['code']}_{i+1}"
            batch_data.append(item)
        return batch_data

    @staticmethod
    def get_invalid_email_variants() -> List[str]:
        return [
            "notanemail",
            "@missinglocal.com",
            "missingdomain@",
            "spaces in@email.com",
            f"{'a'*250}@test.com"
        ]

    @staticmethod
    def get_invalid_phone_variants() -> List[str]:
        return [
            "123",
            "abcdefghij",
            "12345678901234567890",
            "+invalid",
            ""
        ]

    @staticmethod
    def get_boundary_values() -> Dict[str, List[Any]]:
        return {
            "strings": ["", "a", "a" * 255, "a" * 1000],
            "numbers": [0, 1, -1, 2147483647, -2147483648],
            "booleans": [True, False, 1, 0]
        }
