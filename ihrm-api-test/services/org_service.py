from typing import Dict, Optional, List
from utils.request_client import RequestClient


class OrganizationService:
    def __init__(self, client: RequestClient):
        self.client = client

    def create_department(self, payload: Dict) -> Dict:
        response = self.client.post("/api/v1/departments", json=payload)
        return response

    def get_department(self, department_id: str) -> Dict:
        response = self.client.get(f"/api/v1/departments/{department_id}")
        return response

    def update_department(self, department_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/departments/{department_id}", json=payload)
        return response

    def delete_department(self, department_id: str) -> Dict:
        response = self.client.delete(f"/api/v1/departments/{department_id}")
        return response

    def list_departments(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/departments", params=params)
        return response

    def get_organization_tree(self) -> Dict:
        response = self.client.get("/api/v1/departments/tree")
        return response

    def create_position(self, payload: Dict) -> Dict:
        response = self.client.post("/api/v1/positions", json=payload)
        return response

    def get_position(self, position_id: str) -> Dict:
        response = self.client.get(f"/api/v1/positions/{position_id}")
        return response

    def update_position(self, position_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/positions/{position_id}", json=payload)
        return response

    def delete_position(self, position_id: str) -> Dict:
        response = self.client.delete(f"/api/v1/positions/{position_id}")
        return response

    def list_positions(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/positions", params=params)
        return response

    def get_department_employees(self, department_id: str, params: Optional[Dict] = None) -> Dict:
        response = self.client.get(f"/api/v1/departments/{department_id}/employees", params=params)
        return response
