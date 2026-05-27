import os
import yaml
from pathlib import Path


class GlobalConfig:
    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        config_path = Path(__file__).parent / "settings.yaml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

    @property
    def env(self):
        return os.environ.get('IHRM_ENV') or self._config.get('env', 'test')

    @property
    def base_url(self):
        return self._config[self.env]['base_url']

    @property
    def timeout(self):
        return self._config[self.env].get('timeout', 30)

    @property
    def retry_times(self):
        return self._config[self.env].get('retry_times', 2)

    @property
    def database(self):
        return self._config[self.env].get('database', {})

    @property
    def logging_config(self):
        return self._config.get('logging', {})

    def get(self, key, default=None):
        return self._config.get(key, default)


BASE_URL = GlobalConfig().base_url
TIMEOUT = GlobalConfig().timeout
RETRY_TIMES = GlobalConfig().retry_times
DB_CONFIG = GlobalConfig().database
LOGGING_CONFIG = GlobalConfig().logging_config
CURRENT_ENV = GlobalConfig().env
