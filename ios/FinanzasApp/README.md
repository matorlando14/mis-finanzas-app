# FinanzasApp (iOS)

Cliente nativo en SwiftUI, SwiftData y Swift Charts (iOS 17+). Para la arquitectura general y el backend ver el [README principal](../../README.md).

## Módulos

```text
ios/FinanzasApp/
├── App/          # Entry point y ModelContainer con seed de categorías
├── Helpers/      # Formateo monetario y fechas
├── Models/       # Transaccion, CategoriaUsuario, ActivoInversion, TransaccionInversion, Enums
├── Services/     # IAService, SyncService, InversionesService, SpeechRecognizerManager, DTOs
├── Views/        # Dashboard, Inversiones, Estadísticas, Categorías, Ajustes y modales de carga
└── project.yml   # Definición del proyecto para XcodeGen
```

## Abrir y compilar en Xcode

Con XcodeGen (recomendado):

```bash
cd ios/FinanzasApp
xcodegen generate
open FinanzasApp.xcodeproj
```

Para instalar en un iPhone físico con cuenta gratuita de Apple:

1. En **Signing & Capabilities**, elegí tu *Personal Team*.
2. Seleccioná el iPhone y corré con `Cmd + R`.
3. La primera vez, habilitá el certificado en **Ajustes > General > VPN y gestión de dispositivos**.

## Configuración en la app

En la pestaña **Ajustes**:

- **URL del Backend**: `http://localhost:8000` en simulador, o la IP local de tu PC (`http://192.168.x.x:8000`) desde un iPhone en la misma red Wi-Fi.
- **Token Secreto de la API**: el valor de `API_SECRET_TOKEN` configurado en el backend.
- **Token de Sync WhatsApp (opcional)**: `SYNC_API_TOKEN`. Si queda vacío, la app reutiliza `API_SECRET_TOKEN`.
