import time
from typing import Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config.global_config import BASE_URL, TIMEOUT, RETRY_TIMES
from utils.logger import get_logger


class RequestClient:
    def __init__(self, base_url: str = BASE_URL, timeout: int = TIMEOUT, retry_times: int = RETRY_TIMES):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.logger = get_logger(__name__)
        self.session = self._create_session(retry_times)
        self.token: Optional[str] = None

    def _create_session(self, retry_times: int) -> requests.Session:
        session = requests.Session()
        retry_strategy = Retry(
            total=retry_times,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def set_token(self, token: str):
        self.token = token

    def _build_url(self, path: str) -> str:
        if path.startswith(('http://', 'https://')):
            return path
        return f"{self.base_url}{path}"

    def _build_headers(self, headers: Optional[Dict] = None) -> Dict:
        default_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if self.token:
            default_headers["Authorization"] = f"Bearer {self.token}"
        if headers:
            default_headers.update(headers)
        return default_headers

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = self._build_url(path)
        headers = self._build_headers(kwargs.pop('headers', None))
        timeout = kwargs.pop('timeout', self.timeout)

        self.logger.info(f"Request: {method} {url}")
        if 'json' in kwargs:
            self.logger.info(f"Request Body: {kwargs['json']}")
        elif 'data' in kwargs:
            self.logger.info(f"Request Data: {kwargs['data']}")

        start_time = time.time()
        try:
            response = self.session.request(
                method=method,
                url=url,
                headers=headers,
                timeout=timeout,
                **kwargs
            )
            elapsed = time.time() - start_time

            self.logger.info(f"Response: {response.status_code} ({elapsed:.2f}s)")
            self.logger.debug(f"Response Body: {response.text[:1000]}")

            return response
        except requests.exceptions.Timeout:
            self.logger.error(f"Request timeout: {method} {url}")
            raise
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            raise

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    def patch(self, path: str, **kwargs) -> requests.Response:
        return self.request("PATCH", path, **kwargs)


_client = None


def get_client() -> RequestClient:
    global _client
    if _client is None:
        _client = RequestClient()
    return _client


def reset_client():
    global _client
    _client = None
