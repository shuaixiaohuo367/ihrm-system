import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
from config.global_config import LOGGING_CONFIG


class Logger:
    _loggers = {}

    @classmethod
    def get_logger(cls, name: str):
        if name in cls._loggers:
            return cls._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, LOGGING_CONFIG.get('level', 'INFO')))

        if not logger.handlers:
            log_format = logging.Formatter(LOGGING_CONFIG.get('format'))

            console_handler = logging.StreamHandler()
            console_handler.setFormatter(log_format)
            logger.addHandler(console_handler)

            log_dir = Path(LOGGING_CONFIG.get('file_path', 'logs/ihrm_test.log')).parent
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = Path(LOGGING_CONFIG.get('file_path', 'logs/ihrm_test.log'))

            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=LOGGING_CONFIG.get('max_bytes', 10485760),
                backupCount=LOGGING_CONFIG.get('backup_count', 5),
                encoding='utf-8'
            )
            file_handler.setFormatter(log_format)
            logger.addHandler(file_handler)

        cls._loggers[name] = logger
        return logger


def get_logger(name: str = __name__):
    return Logger.get_logger(name)
