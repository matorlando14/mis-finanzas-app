# Mis Finanzas

App personal de finanzas para iOS (SwiftUI + SwiftData) con backend opcional en FastAPI. La hice para registrar gastos e ingresos rápido desde el celular —escribiendo en lenguaje cotidiano, dictando por voz o mandando un mensaje por WhatsApp— y seguir tenencias en acciones de EE. UU. sin depender de planillas.

## Qué hace

- **App iOS offline-first**: los movimientos, categorías y operaciones de inversión se guardan localmente con SwiftData usando `Decimal` para los montos.
- **Carga en lenguaje natural y por voz**: escribís o dictás cosas como `"Gasté 15 lucas en nafta"`, `"Ayer pagué 3000 de luz en efectivo"` o `"Cobré 1.5 palos de sueldo"`. El backend usa Gemini u OpenAI si hay API key configurada, y si no cae en un parser local por reglas con modismos argentinos.
- **Bot de WhatsApp con sincronización ACK**: recibe mensajes por el webhook de Meta Cloud API, evita duplicados con `message_log` en SQLite y guarda los movimientos pendientes hasta que el iPhone los confirma (`/sync-transacciones` + `/sync-confirm`).
- **Módulo de inversiones**: seguimiento de acciones en USD con cotizaciones consultadas vía Yahoo Finance (caché en memoria de 30 s) y ranking de rendimiento por porcentaje o monto.
- **Gráficos y gestión de categorías**: resumen de ingresos/gastos, gráfico por categoría con Swift Charts y alta/edición/baja lógica de categorías.
- **Interfaz web liviana**: el backend sirve una página responsive en `/` para probar la carga sin compilar la app de iOS.
- **CI con GitHub Actions**: ejecuta los tests del backend en Linux y compila el `.ipa` de iOS en `macos-15` usando XcodeGen.

## Capturas

| Dashboard + IA | Inversiones USD | Estadísticas |
| :---: | :---: | :---: |
| ![Dashboard](docs/screenshots/01-dashboard.png) | ![Inversiones](docs/screenshots/02-inversiones.png) | ![Estadísticas](docs/screenshots/03-estadisticas.png) |

*Mockups de alta fidelidad generados a partir de las vistas SwiftUI con datos de demostración.*

## Arquitectura

```mermaid
flowchart LR
    iOS["App iOS (SwiftUI / SwiftData / Speech)"]
    WA["WhatsApp (Meta Cloud API)"]
    API["Backend FastAPI"]
    NLP["Gemini / OpenAI o parser local"]
    DB["SQLite (idempotencia y cola de sync)"]
    YF["Yahoo Finance"]

    iOS -->|"POST /procesar-transaccion"| API
    iOS -->|"GET /cotizaciones"| API
    iOS -->|"GET /sync-transacciones / POST /sync-confirm"| API
    WA -->|"POST /webhook"| API
    API --> NLP
    API --> DB
    API --> YF
```

## Estructura del proyecto

```text
.
├── .github/workflows/build-ios.yml   # Tests de backend y build del .ipa con XcodeGen
├── backend/
│   ├── app/
│   │   ├── core/                     # Configuración, auth Bearer y cliente de WhatsApp
│   │   ├── repositories/             # Interfaces y persistencia SQLite
│   │   ├── static/index.html         # Interfaz web mobile para pruebas
│   │   ├── investments.py            # Endpoints de cotizaciones USD
│   │   ├── main.py                   # Entry point FastAPI y /procesar-transaccion
│   │   ├── schemas.py                # Modelos Pydantic
│   │   ├── services.py               # Orquestación LLM + parser local
│   │   └── whatsapp_router.py        # Webhook Meta y endpoints de sync ACK
│   ├── tests/test_backend.py         # Tests unitarios y de endpoints
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
└── ios/FinanzasApp/
    ├── App/                          # Entry point y ModelContainer
    ├── Helpers/                      # Formateo monetario y fechas
    ├── Models/                       # Modelos SwiftData (transacciones, categorías, inversiones)
    ├── Services/                     # Cliente HTTP, sync WhatsApp, inversiones y voz
    ├── Views/                        # Dashboard, inversiones, estadísticas, categorías y ajustes
    └── project.yml                   # Configuración XcodeGen (iOS 17+)
```

## Stack

- **iOS**: Swift 5.9, SwiftUI, SwiftData, Swift Charts, Speech, XcodeGen (target iOS 17+).
- **Backend**: Python 3.11+, FastAPI, Pydantic, HTTPX, SQLite, python-dotenv, Gemini / OpenAI SDK (opcionales).
- **CI / Deploy**: GitHub Actions (`ubuntu-latest` y `macos-15`), Docker.

## Cómo correrlo en local

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

En `.env` tenés que definir al menos `API_SECRET_TOKEN` (un string largo y aleatorio). Las claves de Gemini, OpenAI y Meta son opcionales: sin ellas el parser funciona localmente y los mensajes de WhatsApp se registran en log sin enviarse.

La documentación interactiva de FastAPI queda en `http://localhost:8000/docs`. Más detalle en [backend/README.md](backend/README.md).

### Tests

```bash
cd backend
python -m unittest discover -s tests -v
```

### App iOS

En macOS con XcodeGen:

```bash
cd ios/FinanzasApp
xcodegen generate
open FinanzasApp.xcodeproj
```

Desde la pestaña **Ajustes** de la app se configura la URL del backend y el token. Para probar contra un backend local desde un iPhone físico en la misma red Wi-Fi, reemplazá `localhost` por la IP de la PC. Más detalle en [ios/FinanzasApp/README.md](ios/FinanzasApp/README.md).

## Seguridad y variables de entorno

- No hay credenciales ni tokens hardcodeados en el código; todo se lee desde variables de entorno (`backend/.env.example`).
- Los endpoints de procesamiento y sincronización (`/procesar-transaccion`, `/sync-transacciones`, `/sync-confirm`) requieren `Authorization: Bearer <token>` y fallan cerrado (`503`) si el token no está configurado.
- `SYNC_API_TOKEN` es opcional: si queda vacío, reutiliza `API_SECRET_TOKEN`.
- `NSAllowsArbitraryLoads` está habilitado en `ios/FinanzasApp/project.yml` solo para poder apuntar a un servidor HTTP local durante desarrollo. En producción conviene usar HTTPS.

## Licencia

[MIT](LICENSE)
