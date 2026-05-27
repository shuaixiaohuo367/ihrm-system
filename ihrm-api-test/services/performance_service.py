from typing import Dict, Optional, List
from utils.request_client import RequestClient


class PerformanceService:
    def __init__(self, client: RequestClient):
        self.client = client

    def create_template(self, payload: Dict) -> Dict:
        response = self.client.post("/api/v1/performance/templates", json=payload)
        return response

    def get_template(self, template_id: str) -> Dict:
        response = self.client.get(f"/api/v1/performance/templates/{template_id}")
        return response

    def update_template(self, template_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/performance/templates/{template_id}", json=payload)
        return response

    def delete_template(self, template_id: str) -> Dict:
        response = self.client.delete(f"/api/v1/performance/templates/{template_id}")
        return response

    def list_templates(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/performance/templates", params=params)
        return response

    def submit_review(self, payload: Dict) -> Dict:
        response = self.client.post("/api/v1/performance/reviews", json=payload)
        return response

    def get_review(self, review_id: str) -> Dict:
        response = self.client.get(f"/api/v1/performance/reviews/{review_id}")
        return response

    def update_review(self, review_id: str, payload: Dict) -> Dict:
        response = self.client.put(f"/api/v1/performance/reviews/{review_id}", json=payload)
        return response

    def delete_review(self, review_id: str) -> Dict:
        response = self.client.delete(f"/api/v1/performance/reviews/{review_id}")
        return response

    def list_reviews(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/performance/reviews", params=params)
        return response

    def get_employee_reviews(self, employee_id: str, params: Optional[Dict] = None) -> Dict:
        response = self.client.get(f"/api/v1/performance/employees/{employee_id}/reviews", params=params)
        return response

    def approve_review(self, review_id: str, payload: Dict) -> Dict:
        response = self.client.post(f"/api/v1/performance/reviews/{review_id}/approve", json=payload)
        return response

    def reject_review(self, review_id: str, payload: Dict) -> Dict:
        response = self.client.post(f"/api/v1/performance/reviews/{review_id}/reject", json=payload)
        return response

    def get_review_statistics(self, params: Optional[Dict] = None) -> Dict:
        response = self.client.get("/api/v1/performance/statistics", params=params)
        return response
