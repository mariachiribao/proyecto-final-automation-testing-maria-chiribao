"""
Módulo de Logging Centralizado
------------------------------
Provee una configuración estandarizada del módulo `logging` de Python para
registrar pasos clave durante la ejecución de pruebas UI y API tanto en
archivo (`logs/execution.log`) como en la salida capturada por Pytest y el
reporte HTML.
"""

import logging
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE_PATH = os.path.join(LOGS_DIR, "execution.log")

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_file_handler_configured = False


def _configure_file_handler() -> None:
    """Configura un único FileHandler en el logger del framework."""
    global _file_handler_configured
    if _file_handler_configured:
        return

    os.makedirs(LOGS_DIR, exist_ok=True)
    framework_logger = logging.getLogger("automation")
    framework_logger.setLevel(logging.INFO)

    # Evitar duplicar handlers si se reimporta el módulo
    if not any(
        isinstance(h, logging.FileHandler)
        and os.path.abspath(getattr(h, "baseFilename", "")) == os.path.abspath(LOG_FILE_PATH)
        for h in framework_logger.handlers
    ):
        file_handler = logging.FileHandler(LOG_FILE_PATH, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT))
        framework_logger.addHandler(file_handler)

    # Propagar al root logger para que Pytest y pytest-html capturen cada paso
    framework_logger.propagate = True
    _file_handler_configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Retorna un logger jerárquico bajo el namespace `automation.<name>`.

    :param name: Nombre del módulo o componente (ej. __name__).
    :return: Instancia configurada de logging.Logger.
    """
    _configure_file_handler()
    if name.startswith("automation."):
        logger_name = name
    else:
        logger_name = f"automation.{name}"
    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.INFO)
    return logger
