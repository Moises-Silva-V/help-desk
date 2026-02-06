"""
Módulo de conexión a base de datos MySQL
"""
import mysql.connector
from mysql.connector import Error, pooling
from typing import Optional
from infra.config import Config
from domain.exceptions import DatabaseError


class Database:
    """Clase para manejar la conexión a MySQL"""

    _connection_pool: Optional[pooling.MySQLConnectionPool] = None

    @classmethod
    def get_pool(cls) -> pooling.MySQLConnectionPool:
        """Obtiene o crea el pool de conexiones"""
        if cls._connection_pool is None:
            try:
                cls._connection_pool = pooling.MySQLConnectionPool(
                    pool_name="helpdesk_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    **Config.get_db_config()
                )
            except Error as e:
                raise DatabaseError(f"Error al crear pool de conexiones: {e}")

        return cls._connection_pool

    @classmethod
    def get_connection(cls):
        """Obtiene una conexión del pool"""
        try:
            pool = cls.get_pool()
            connection = pool.get_connection()
            return connection
        except Error as e:
            raise DatabaseError(f"Error al obtener conexión: {e}")

    @classmethod
    def test_connection(cls) -> bool:
        """Prueba la conexión a la base de datos"""
        try:
            conn = cls.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False

    @classmethod
    def close_pool(cls) -> None:
        """Cierra el pool de conexiones"""
        if cls._connection_pool:
            try:
                # El pool se cerrará automáticamente al finalizar el programa
                cls._connection_pool = None
            except Exception as e:
                print(f"Error al cerrar pool: {e}")


class DatabaseConnection:
    """Context manager para conexiones a la base de datos"""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def __enter__(self):
        """Abre conexión y cursor"""
        self.connection = Database.get_connection()
        self.cursor = self.connection.cursor(dictionary=True)
        return self.cursor

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Cierra cursor y conexión"""
        if exc_type is not None:
            # Si hubo error, hacer rollback
            if self.connection:
                self.connection.rollback()
        else:
            # Si todo bien, hacer commit
            if self.connection:
                self.connection.commit()

        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

        # No propagar la excepción
        return False
