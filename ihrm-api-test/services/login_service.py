from typing import Dict, Optional
from utils.request_client import RequestClient


class LoginService:
    def __init__(self, client: RequestClient):
        self.client = client

    def login(self, username: str, password: str) -> Dict:
        payload = {
            "username": username,
            "password": password
        }
        response = self.client.post("/api/v1/login", json=payload)
        return response

    def logout(self) -> Dict:
        response = self.client.post("/api/v1/logout")
        return response

    def refresh_token(self, refresh_token: str) -> Dict:
        payload = {
            "refresh_token": refresh_token
        }
        response = self.client.post("/api/v1/token/refresh", json=payload)
        return response

    def get_current_user(self) -> Dict:
        response = self.client.get("/api/v1/user/current")
        return response

    def verify_token(self, token: str) -> Dict:
        headers = {"Authorization": f"Bearer {token}"}
        response = self.client.get("/api/v1/token/verify", headers=headers)
        return response
