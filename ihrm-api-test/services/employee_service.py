from typing import Dict, Optional, List
from utils.request_client import RequestClient


class EmployeeService:
    def __init__(self, client: RequestClient):
        self.client = client

    def create_employee(self, payload: Dict) -> Dict:
        response = self.client.post("/api/v1/employees", json=payload)
        return response

    def get_employee(self, employee_id: str) -> Dict:
        response = self.client.get(f"/api/v1/employees/{employee_id}")
        return response

    def update_employee(self, employee_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/employees/{employee_id}", json=payload)
        return response

    def delete_employee(self, employee_id: str) -> Dict:
        response = self.client.delete(f"/api/v1/employees/{employee_id}")
        return response

    def list_employees(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/employees", params=params)
        return response

    def batch_import_employees(self, employees: List[Dict]) -> Dict:
        payload = {"employees": employees}
        response = self.client.post("/api/v1/employees/batch", json=payload)
        return response

    def change_employee_status(self, employee_id: str, status: int) -> Dict:
        payload = {"status": status}
        response = self.client.patch(f"/api/v1/employees/{employee_id}/status", json=payload)
        return response

    def get_employee_profile(self, employee_id: str) -> Dict:
        response = self.client.get(f"/api/v1/employees/{employee_id}/profile")
        return response

    def update_employee_profile(self, employee_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/employees/{employee_id}/profile", json=payload)
        return response

    def search_employees(self, keyword: str, params: Optional[Dict] = None) -> Dict:
        search_params = {"keyword": keyword}
        if params:
            search_params.update(params)
        response = self.client.get("/api/v1/employees/search", params=search_params)
        return response
