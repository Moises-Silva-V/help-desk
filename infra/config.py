"""
Configuración del sistema desde variables de entorno
"""
import os
from typing import Optional


class Config:
    """Clase de configuración del sistema"""

    # Configuración de Base de Datos
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', '3306'))
    DB_USER: str = os.getenv('DB_USER', 'root')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', '')
    DB_NAME: str = os.getenv('DB_NAME', 'helpdesk_db')

    # Configuración de Seguridad
    HASH_ITERATIONS: int = int(os.getenv('HASH_ITERATIONS', '100000'))
    SALT_LENGTH: int = int(os.getenv('SALT_LENGTH', '16'))

    # Configuración de la Aplicación
    APP_NAME: str = os.getenv('APP_NAME', 'HelpDesk Coyhaique')
    APP_VERSION: str = os.getenv('APP_VERSION', '1.0.0')
    DEBUG: bool = os.getenv('DEBUG', 'False').lower() == 'true'

    @classmethod
    def get_db_config(cls) -> dict:
        """Retorna la configuración de la base de datos"""
        return {
            'host': cls.DB_HOST,
            'port': cls.DB_PORT,
            'user': cls.DB_USER,
            'password': cls.DB_PASSWORD,
            'database': cls.DB_NAME
        }

    @classmethod
    def load_from_env_file(cls, filepath: str = '.env') -> None:
        """Carga configuración desde archivo .env"""
        if not os.path.exists(filepath):
            return

        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()
