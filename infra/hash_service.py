"""
Servicio de hash de contraseñas usando PBKDF2
Implementa el algoritmo recomendado para seguridad
"""
import os
import hashlib
import hmac
from typing import Tuple
from infra.config import Config


class HashService:
    """Servicio para hash y verificación de contraseñas usando PBKDF2"""

    @staticmethod
    def hash_password(password: str, salt: bytes = None, iterations: int = None) -> str:
        """
        Genera un hash seguro de la contraseña usando PBKDF2-HMAC-SHA256

        Args:
            password: Contraseña en texto plano
            salt: Salt opcional (se genera si no se proporciona)
            iterations: Número de iteraciones (por defecto desde config)

        Returns:
            String en formato: salt_hex:iterations:hash_hex
        """
        if salt is None:
            salt = os.urandom(Config.SALT_LENGTH)

        if iterations is None:
            iterations = Config.HASH_ITERATIONS

        # Generar hash usando PBKDF2-HMAC-SHA256
        dk = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            iterations
        )

        # Formato: salt_hex:iterations:hash_hex
        return f"{salt.hex()}:{iterations}:{dk.hex()}"

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        """
        Verifica si una contraseña coincide con un hash almacenado

        Args:
            password: Contraseña en texto plano a verificar
            stored_hash: Hash almacenado en formato salt_hex:iterations:hash_hex

        Returns:
            True si la contraseña es correcta, False en caso contrario
        """
        try:
            # Separar componentes del hash almacenado
            parts = stored_hash.split(':')
            if len(parts) != 3:
                return False

            salt_hex, iterations_str, dk_hex = parts
            salt = bytes.fromhex(salt_hex)
            iterations = int(iterations_str)

            # Generar hash con la misma salt e iteraciones
            dk_check = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt,
                iterations
            )

            # Comparación segura contra timing attacks
            return hmac.compare_digest(dk_check.hex(), dk_hex)

        except (ValueError, AttributeError):
            return False
