# Backend - Mis Finanzas

API en FastAPI que procesa movimientos en lenguaje natural, expone cotizaciones de acciones en USD y recibe mensajes de WhatsApp para sincronizarlos con la app iOS. Para la vista general del proyecto ver el [README principal](../README.md).

## Endpoints principales

- `GET /health` — estado del servicio.
- `POST /procesar-transaccion` — requiere `Authorization: Bearer <API_SECRET_TOKEN>`. Usa Gemini u OpenAI si hay key; si no, el parser local por reglas.
- `GET /cotizaciones?tickers=AAPL,TSLA` y `GET /cotizacion/{ticker}` — cotizaciones desde Yahoo Finance con caché de 30 s.
- `GET /webhook` y `POST /webhook` — verificación y recepción de mensajes de Meta WhatsApp Cloud API con control de idempotencia en SQLite.
- `GET /sync-transacciones` y `POST /sync-confirm` — cola de sincronización con patrón ACK para iOS; requieren `SYNC_API_TOKEN` (o `API_SECRET_TOKEN` si no está definido).

## Ejecutar localmente

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Copiar `.env.example` a `.env` y completar `API_SECRET_TOKEN` (el resto es opcional según lo que quieras habilitar).
3. Levantar el servidor:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. Documentación Swagger en `http://localhost:8000/docs`.

## Docker

```bash
docker build -t mis-finanzas-backend .
docker run --env-file .env -p 8000:8000 mis-finanzas-backend
```

## Tests

```bash
python -m unittest discover -s tests -v
```
