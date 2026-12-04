import uuid
from django.test import TransactionTestCase
from .models import Usuarios, Cultivos, RegistrosRiego, Cosechas
from datetime import date, datetime
from decimal import Decimal
from django.db import connection, IntegrityError
from .models import *

class CultivoCompletoModelsTest(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        prev_autocommit = connection.get_autocommit()
        connection.set_autocommit(True)
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios(
                    id_usuarios INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    password VARCHAR(128) NOT NULL,
                    rol VARCHAR(20) NULL,
                    fecha_registro DATETIME(6) NOT NULL
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS cultivos(
                    id_cultivos INT AUTO_INCREMENT PRIMARY KEY,
                    usuario_id INT NOT NULL,
                    nombre_tipo VARCHAR(100) NOT NULL,
                    ubicacion_torre VARCHAR(100) NOT NULL,
                    fecha_siembra DATE NOT NULL,
                    fecha_estimada_cosecha DATE NULL,
                    estado VARCHAR(30) NULL,
                    CONSTRAINT fk_cultivos_usuario
                    FOREIGN KEY (usuario_id) REFERENCES usuarios (id_usuarios)
                    );
                """)
        finally:
            connection.set_autocommit(prev_autocommit)

    def setUp(self):
        sufijo= uuid.uuid4().hex[:8]

        self.Usuarios = Usuarios.objects.create(
            username=f"raulito_{sufijo}",
            email=f"raul_{sufijo}@5",
            password="123",
            rol="productor",
        )
        self.Cultivos = Cultivos.objects.create(
            usuario = self.Usuarios,
            nombre_tipo="Acelga",
            ubicacion_torre="Torre D - Nivel 5",
            fecha_siembra=date(2026,11,29),
            fecha_estimada_cosecha=date(2026,11,7),
            estado="En Crecimiento",
        )
    def test_creacion_usuario(self):
        self.assertTrue(self.Usuarios.username.startswith("raulito"))
        self.assertEqual(self.Usuarios.rol, "productor")
        self.assertIsNotNone(self.Usuarios.id_usuarios)

    def test_creacion_cultivo(self):
        self.assertEqual(self.Cultivos.nombre_tipo, "Acelga")
        self.assertEqual(self.Cultivos.estado, "En Crecimiento")
        self.assertIsNotNone(self.Cultivos.id_cultivos)

    def test_creacion_riego(self):
        self.riego = RegistrosRiego.objects.create(
            cultivos= self.Cultivos,
            fecha_hora=datetime(2026,10,28,11,33,00),
            litros_agua=35.000,
            observaciones="Solución: Vitaminas de crecimiento | Notas: hfh "
        )
        self.assertEqual(self.riego.cultivos, self.Cultivos)
        self.assertEqual(self.riego.litros_agua, 35.000)
        self.assertIsNotNone(self.riego.id_riego)

    def test_creacion_cosecha(self):
        self.cosecha = Cosechas.objects.create(
            cultivo= self.Cultivos,
            fecha_cosecha=date(2026,11,14),
            peso_total_kg=Decimal('5.00'),
            calidad="Buena",
            observaciones="fvfdv"
        )
        self.assertEqual(self.cosecha.cultivo, self.Cultivos)
        self.assertEqual(self.cosecha.peso_total_kg, 5.00)
        self.assertEqual(self.cosecha.calidad, "Buena")
        self.assertIsNotNone(self.cosecha.id_cosecha)
    
    def test_error_username_duplicado(self):
        with self.assertRaises(IntegrityError):
            Usuarios.objects.create(
                username= self.Usuarios.username,
                email= f"otro_{uuid.uuid4().hex[:6]}@gmail.com",
                password="otro_password",
                rol="Empleado",
            )