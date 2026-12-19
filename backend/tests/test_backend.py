import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.repositories.sqlite_repo import SQLiteDatabaseManager
from app.schemas import CategoriaInput, TransaccionRequest
from app.services import _procesar_con_reglas_locales


CATEGORIAS_BASE = [
    CategoriaInput(id="cat-super", nombre="Supermercado"),
    CategoriaInput(id="cat-comida", nombre="Comida & Salidas"),
    CategoriaInput(id="cat-servicios", nombre="Servicios & Impuestos"),
    CategoriaInput(id="cat-transporte", nombre="Transporte & Combustible"),
    CategoriaInput(id="cat-sueldo", nombre="Sueldo & Honorarios"),
]


class ParserLocalTests(unittest.TestCase):
    def _parse(self, texto: str, fecha_actual: str = "2026-09-10T12:00:00"):
        req = TransaccionRequest(
            texto=texto,
            fecha_actual=fecha_actual,
            categorias=CATEGORIAS_BASE,
        )
        return _procesar_con_reglas_locales(req)

    def test_modismo_lucas_y_categoria(self):
        res = self._parse("Gasté 15 lucas en nafta")
        self.assertEqual(res.estado, "ok")
        self.assertEqual(res.transaccion.monto, 15000.0)
        self.assertEqual(res.transaccion.tipo, "gasto")
        self.assertEqual(res.transaccion.metodo_pago, "mercado_pago")
        self.assertEqual(res.transaccion.categoria_id, "cat-transporte")

    def test_modismo_palos_ingreso(self):
        res = self._parse("Cobré 1.5 palos de sueldo")
        self.assertEqual(res.estado, "ok")
        self.assertEqual(res.transaccion.monto, 1500000.0)
        self.assertEqual(res.transaccion.tipo, "ingreso")
        self.assertEqual(res.transaccion.categoria_id, "cat-sueldo")

    def test_notacion_k(self):
        res = self._parse("20k en super")
        self.assertEqual(res.estado, "ok")
        self.assertEqual(res.transaccion.monto, 20000.0)
        self.assertEqual(res.transaccion.categoria_id, "cat-super")

    def test_formato_miles_y_decimales_ar(self):
        res = self._parse("Pagué $15.000,50 de carne")
        self.assertEqual(res.estado, "ok")
        self.assertEqual(res.transaccion.monto, 15000.5)
        self.assertEqual(res.transaccion.categoria_id, "cat-comida")

    def test_efectivo_y_fecha_ayer(self):
        res = self._parse("Ayer pagué 3000 de luz en efectivo", "2026-09-10T15:00:00")
        self.assertEqual(res.estado, "ok")
        self.assertEqual(res.transaccion.monto, 3000.0)
        self.assertEqual(res.transaccion.metodo_pago, "efectivo")
        self.assertEqual(res.transaccion.fecha, "2026-09-09")
        self.assertEqual(res.transaccion.categoria_id, "cat-servicios")

    def test_saludo_no_es_transaccion(self):
        res = self._parse("hola como estas")
        self.assertEqual(res.estado, "no_transaccion")
        self.assertIsNone(res.transaccion)

    def test_falta_monto_pide_aclaracion(self):
        res = self._parse("compré en el super")
        self.assertEqual(res.estado, "requiere_aclaracion")
        self.assertEqual(res.campos_faltantes, ["monto"])


class ApiTests(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_db_path = settings.SQLITE_DB_PATH
        self._orig_api_token = settings.API_SECRET_TOKEN
        self._orig_sync_token = settings.SYNC_API_TOKEN
        self._orig_verify_token = settings.META_VERIFY_TOKEN

        settings.SQLITE_DB_PATH = str(Path(self._tmpdir.name) / "test_sync.db")
        settings.API_SECRET_TOKEN = "test-api-token"
        settings.SYNC_API_TOKEN = "test-sync-token"
        settings.META_VERIFY_TOKEN = "test-verify-token"

        SQLiteDatabaseManager._instance = None
        SQLiteDatabaseManager()
        self.client = TestClient(app)

    def tearDown(self):
        settings.SQLITE_DB_PATH = self._orig_db_path
        settings.API_SECRET_TOKEN = self._orig_api_token
        settings.SYNC_API_TOKEN = self._orig_sync_token
        settings.META_VERIFY_TOKEN = self._orig_verify_token
        SQLiteDatabaseManager._instance = None
        self._tmpdir.cleanup()

    def test_health(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "healthy")

    def test_procesar_transaccion_auth(self):
        payload = {
            "texto": "1500 carne",
            "fecha_actual": "2026-09-10T10:00:00",
            "categorias": [{"id": "cat-comida", "nombre": "Comida"}],
        }
        self.assertEqual(self.client.post("/procesar-transaccion", json=payload).status_code, 401)

        bad_headers = {"Authorization": "Bearer incorrecto"}
        self.assertEqual(
            self.client.post("/procesar-transaccion", json=payload, headers=bad_headers).status_code,
            401,
        )

        settings.API_SECRET_TOKEN = ""
        self.assertEqual(
            self.client.post(
                "/procesar-transaccion",
                json=payload,
                headers={"Authorization": "Bearer test-api-token"},
            ).status_code,
            503,
        )

        settings.API_SECRET_TOKEN = "test-api-token"
        ok_resp = self.client.post(
            "/procesar-transaccion",
            json=payload,
            headers={"Authorization": "Bearer test-api-token"},
        )
        self.assertEqual(ok_resp.status_code, 200)
        self.assertEqual(ok_resp.json()["estado"], "ok")
        self.assertEqual(ok_resp.json()["transaccion"]["monto"], 1500.0)

    def test_sync_auth_y_fallback(self):
        self.assertEqual(self.client.get("/sync-transacciones").status_code, 401)
        self.assertEqual(
            self.client.post("/sync-confirm", json={"transaction_ids": []}).status_code,
            401,
        )

        resp_sync = self.client.get(
            "/sync-transacciones",
            headers={"Authorization": "Bearer test-sync-token"},
        )
        self.assertEqual(resp_sync.status_code, 200)
        self.assertEqual(resp_sync.json()["cantidad"], 0)

        # Si SYNC_API_TOKEN queda vacío, reutiliza API_SECRET_TOKEN
        settings.SYNC_API_TOKEN = ""
        resp_fallback = self.client.get(
            "/sync-transacciones",
            headers={"Authorization": "Bearer test-api-token"},
        )
        self.assertEqual(resp_fallback.status_code, 200)

    def test_webhook_verify(self):
        resp_ok = self.client.get(
            "/webhook",
            params={
                "hub.mode": "subscribe",
                "hub.challenge": "12345",
                "hub.verify_token": "test-verify-token",
            },
        )
        self.assertEqual(resp_ok.status_code, 200)
        self.assertEqual(resp_ok.text, "12345")

        resp_bad = self.client.get(
            "/webhook",
            params={
                "hub.mode": "subscribe",
                "hub.challenge": "12345",
                "hub.verify_token": "otro",
            },
        )
        self.assertEqual(resp_bad.status_code, 403)

        settings.META_VERIFY_TOKEN = ""
        resp_unconfigured = self.client.get(
            "/webhook",
            params={
                "hub.mode": "subscribe",
                "hub.challenge": "12345",
                "hub.verify_token": "test-verify-token",
            },
        )
        self.assertEqual(resp_unconfigured.status_code, 503)

    def test_webhook_idempotencia_y_ack(self):
        body = {
            "object": "whatsapp_business_account",
            "entry": [
                {
                    "changes": [
                        {
                            "value": {
                                "messages": [
                                    {
                                        "id": "wamid.test.1",
                                        "from": "5491100000000",
                                        "type": "text",
                                        "text": {"body": "Gasté 10 lucas en nafta"},
                                    }
                                ]
                            }
                        }
                    ]
                }
            ],
        }

        with patch("app.whatsapp_router.whatsapp_sender.enviar_mensaje", new=AsyncMock(return_value=True)):
            r1 = self.client.post("/webhook", json=body)
            r2 = self.client.post("/webhook", json=body)

        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)

        headers = {"Authorization": "Bearer test-sync-token"}
        pendientes = self.client.get("/sync-transacciones", headers=headers).json()
        self.assertEqual(pendientes["cantidad"], 1)

        tx_id = pendientes["transacciones_pendientes"][0]["transaction_id"]
        confirm = self.client.post("/sync-confirm", json={"transaction_ids": [tx_id]}, headers=headers)
        self.assertEqual(confirm.status_code, 200)
        self.assertEqual(confirm.json()["filas_actualizadas"], 1)

        despues = self.client.get("/sync-transacciones", headers=headers).json()
        self.assertEqual(despues["cantidad"], 0)


if __name__ == "__main__":
    unittest.main()
