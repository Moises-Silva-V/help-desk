"""
Módulo de inicialización de base de datos
Crea las tablas y estructura necesaria para el sistema HelpDesk
"""
import mysql.connector
from mysql.connector import Error
from infra.config import Config
from infra.hash_service import HashService


class DatabaseInitializer:
    """Clase para inicializar y configurar la base de datos"""

    # Script SQL para crear las tablas
    CREATE_TABLES_SQL = """
    -- Tabla de usuarios
    CREATE TABLE IF NOT EXISTS usuario (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(120) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        role ENUM('AGENTE','SUPERVISOR', 'PUBLICADOR') NOT NULL DEFAULT 'PUBLICADOR',
        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_username (username),
        INDEX idx_email (email)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

    -- Tabla de tickets
    CREATE TABLE IF NOT EXISTS ticket (
        id INT AUTO_INCREMENT PRIMARY KEY,
        titulo VARCHAR(120) NOT NULL,
        descripcion TEXT NOT NULL,
        estado ENUM('ABIERTO','EN_PROCESO','EN_ESPERA','RESUELTO','CERRADO') NOT NULL DEFAULT 'ABIERTO',
        creado_por INT NOT NULL,
        asignado_a INT NULL,
        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        actualizado_en TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
        CONSTRAINT fk_ticket_creado_por FOREIGN KEY (creado_por) REFERENCES usuario(id) ON DELETE CASCADE,
        CONSTRAINT fk_ticket_asignado_a FOREIGN KEY (asignado_a) REFERENCES usuario(id) ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

    -- Tabla de comentarios
    CREATE TABLE IF NOT EXISTS comentario (
        id INT AUTO_INCREMENT PRIMARY KEY,
        ticket_id INT NOT NULL,
        autor_id INT NOT NULL,
        texto TEXT NOT NULL,
        creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_com_ticket FOREIGN KEY (ticket_id) REFERENCES ticket(id) ON DELETE CASCADE,
        CONSTRAINT fk_com_autor FOREIGN KEY (autor_id) REFERENCES usuario(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """

    # Script SQL para crear índices
    CREATE_INDEXES_SQL = """
    CREATE INDEX IF NOT EXISTS idx_ticket_estado ON ticket(estado);
    CREATE INDEX IF NOT EXISTS idx_ticket_asignado ON ticket(asignado_a);
    CREATE INDEX IF NOT EXISTS idx_ticket_creado_por ON ticket(creado_por);
    CREATE INDEX IF NOT EXISTS idx_comentario_ticket ON comentario(ticket_id);
    """

    @staticmethod
    def create_database_if_not_exists() -> bool:
        """
        Crea la base de datos si no existe

        Returns:
            True si se creó o ya existía, False si hubo error
        """
        try:
            # Conectar sin especificar base de datos
            connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )

            cursor = connection.cursor()

            # Crear base de datos si no existe
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME} "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )

            print(
                f"✓ Base de datos '{Config.DB_NAME}' verificada/creada correctamente")

            cursor.close()
            connection.close()
            return True

        except Error as e:
            print(f"✗ Error al crear base de datos: {e}")
            return False

    @staticmethod
    def create_tables() -> bool:
        """
        Crea todas las tablas del sistema

        Returns:
            True si se crearon correctamente, False si hubo error
        """
        try:
            connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )

            cursor = connection.cursor()

            # Ejecutar cada sentencia CREATE TABLE por separado
            for statement in DatabaseInitializer.CREATE_TABLES_SQL.split(';'):
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    cursor.execute(statement)

            connection.commit()
            print("✓ Tablas creadas correctamente")

            # Crear índices
            for statement in DatabaseInitializer.CREATE_INDEXES_SQL.split(';'):
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    try:
                        cursor.execute(statement)
                    except Error:
                        pass  # Índice ya existe

            connection.commit()
            print("✓ Índices creados correctamente")

            cursor.close()
            connection.close()
            return True

        except Error as e:
            print(f"✗ Error al crear tablas: {e}")
            return False

    @staticmethod
    def insert_sample_users() -> bool:
        """
        Inserta usuarios de ejemplo para pruebas
        Contraseña para todos: admin123

        Returns:
            True si se insertaron correctamente
        """
        try:
            connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME
            )

            cursor = connection.cursor()

            # Verificar si ya existen usuarios
            cursor.execute("SELECT COUNT(*) as total FROM usuario")
            result = cursor.fetchone()

            if result[0] > 0:
                print(
                    "⚠ Ya existen usuarios en la base de datos, omitiendo inserción de datos de ejemplo")
                cursor.close()
                connection.close()
                return True

            # Hash de la contraseña "admin123"
            password_hash = HashService.hash_password("admin123")

            # Usuarios de ejemplo
            usuarios = [
                ('admin', 'admin@sursoporte.cl', password_hash, 'SUPERVISOR'),
                ('agente1', 'agente1@sursoporte.cl', password_hash, 'AGENTE'),
                ('agente2', 'agente2@sursoporte.cl', password_hash, 'AGENTE'),
                ('user1', 'user1@sursoporte.cl', password_hash, 'PUBLICADOR'),
                ('user2', 'user2@sursoporte.cl', password_hash, 'PUBLICADOR')
            ]

            insert_query = """
            INSERT INTO usuario (username, email, password_hash, role) 
            VALUES (%s, %s, %s, %s)
            """

            cursor.executemany(insert_query, usuarios)
            connection.commit()

            print(
                f"✓ {cursor.rowcount} usuarios de ejemplo insertados correctamente")
            print("\n--- CREDENCIALES DE PRUEBA ---")
            print("Contraseña para todos los usuarios: admin123")
            print("\nSupervisor:")
            print("  - Usuario: admin")
            print("\nAgentes:")
            print("  - Usuario: agente1")
            print("  - Usuario: agente2")
            print("\nPublicadores:")
            print("  - Usuario: user1")
            print("  - Usuario: user2")
            print("------------------------------\n")

            cursor.close()
            connection.close()
            return True

        except Error as e:
            print(f"✗ Error al insertar usuarios de ejemplo: {e}")
            return False

    @staticmethod
    def initialize_database(with_sample_data: bool = True) -> bool:
        """
        Inicializa completamente la base de datos

        Args:
            with_sample_data: Si True, inserta datos de ejemplo

        Returns:
            True si la inicialización fue exitosa
        """
        print("\n" + "="*50)
        print("INICIALIZACIÓN DE BASE DE DATOS - HELPDESK")
        print("="*50 + "\n")

        # Paso 1: Crear base de datos
        print("Paso 1: Creando base de datos...")
        if not DatabaseInitializer.create_database_if_not_exists():
            return False

        # Paso 2: Crear tablas
        print("\nPaso 2: Creando tablas...")
        if not DatabaseInitializer.create_tables():
            return False

        # Paso 3: Insertar datos de ejemplo (opcional)
        if with_sample_data:
            print("\nPaso 3: Insertando datos de ejemplo...")
            if not DatabaseInitializer.insert_sample_users():
                return False

        print("\n" + "="*50)
        print("✓ INICIALIZACIÓN COMPLETADA EXITOSAMENTE")
        print("="*50 + "\n")

        return True

    @staticmethod
    def reset_database() -> bool:
        """
        CUIDADO: Elimina y recrea toda la base de datos
        Solo para desarrollo/pruebas

        Returns:
            True si se ejecutó correctamente
        """
        try:
            connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )

            cursor = connection.cursor()

            print(
                f"⚠ ADVERTENCIA: Eliminando base de datos '{Config.DB_NAME}'...")
            cursor.execute(f"DROP DATABASE IF EXISTS {Config.DB_NAME}")

            cursor.close()
            connection.close()

            print("✓ Base de datos eliminada")

            # Reinicializar
            return DatabaseInitializer.initialize_database(with_sample_data=True)

        except Error as e:
            print(f"✗ Error al resetear base de datos: {e}")
            return False


# Función de utilidad para uso directo
def init_db(sample_data: bool = True) -> bool:
    """
    Función helper para inicializar la base de datos

    Args:
        sample_data: Si True, inserta usuarios de ejemplo

    Returns:
        True si la inicialización fue exitosa
    """
    return DatabaseInitializer.initialize_database(with_sample_data=sample_data)


# Si se ejecuta directamente este archivo
if __name__ == "__main__":
    import sys

    # Cargar configuración desde .env
    Config.load_from_env_file()

    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        print("\n⚠⚠⚠ MODO RESET - SE ELIMINARÁ TODA LA BASE DE DATOS ⚠⚠⚠")
        confirm = input("¿Estás seguro? Escribe 'SI' para confirmar: ")
        if confirm == "SI":
            DatabaseInitializer.reset_database()
        else:
            print("Operación cancelada")
    else:
        # Inicialización normal
        DatabaseInitializer.initialize_database(with_sample_data=True)
