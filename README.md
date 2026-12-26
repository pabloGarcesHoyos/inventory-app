# Sistema de inventarios

[![Inventory API CI](https://github.com/pabloGarcesHoyos/inventory-app/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/pabloGarcesHoyos/inventory-app/actions/workflows/ci.yml)

API REST en Python para controlar el inventario de una organización: productos, entradas, salidas, historial y alertas de stock mínimo.

Es un proyecto universitario en equipo de tres: Pablo Garcés Hoyos, Jilmar Said Veloza Páez y Sara Ruiz.

## Qué hace

- Registra usuarios y los autentica con JWT. Hay tres roles: administrador, operador y auditor.
- Crea y actualiza productos con SKU único.
- Registra entradas y salidas. Cada movimiento guarda el stock anterior, el nuevo, el usuario y la fecha.
- Rechaza una salida si no hay stock suficiente, sin cambiar el producto.
- Genera una alerta cuando una salida deja el stock por debajo del mínimo.
- Entrega un reporte del inventario en JSON.

![Endpoints de la API en Swagger](docs/swagger.png)

## Stack

Python 3.11, FastAPI, SQLAlchemy, Pydantic, SQLite, python-jose (JWT), passlib con bcrypt, pytest, Docker y GitHub Actions.

## Arquitectura

```mermaid
flowchart LR
    C[Cliente] --> R[Rutas FastAPI]
    R --> S[Servicios]
    S --> P[Repositorios]
    P --> D[(SQLite)]
    R -.-> A[JWT y roles]
```

- **Capas separadas.** Las rutas traducen HTTP, los servicios tienen las reglas y los repositorios consultan la base de datos. Así una regla se cambia en un solo lugar.
- **Movimientos inmutables.** Editar o borrar un movimiento responde `403`. El historial sirve como registro de auditoría; un error se corrige con otro movimiento.
- **Stock y movimiento en la misma transacción.** Se guardan con un único `commit`, para que el saldo y el historial no se separen.
- **Borrado lógico de usuarios.** Un usuario eliminado queda `INACTIVO` y no puede entrar, pero sus movimientos conservan el autor.

## Cómo ejecutarlo

```bash
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.main:app --reload
```

La API queda en `http://localhost:8000` y la documentación interactiva en `http://localhost:8000/docs`. Las tablas se crean al arrancar.

Con Docker (también hay un `docker-compose.yml`):

```bash
docker build -t inventory-api .
docker run -p 8000:8000 inventory-api
```

La configuración se lee de variables de entorno o de un archivo `.env`; `.env.example` trae valores de desarrollo. Si `ENVIRONMENT` no es `development`, la aplicación no arranca con la clave JWT de ejemplo.

## Uso

Crear un usuario y entrar:

```bash
curl -X POST localhost:8000/api/usuarios -H "Content-Type: application/json" \
  -d '{"nombre":"Admin Demo","email":"admin@example.com","password":"Segura#123","rol":"ADMINISTRADOR"}'

curl -X POST localhost:8000/api/auth/login -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"Segura#123"}'
```

Con el `access_token` de la respuesta, crear un producto y registrar una salida:

```bash
TOKEN="pega-aqui-el-token"

curl -X POST localhost:8000/api/productos -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"nombre":"Resma de papel","sku":"PAP-001","categoria":"INSUMOS","stock_inicial":50,"stock_minimo":10,"unidad":"unidades"}'

curl -X POST localhost:8000/api/movimientos/salida -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"producto_id":1,"cantidad":45,"motivo":"Consumo interno"}'
```

El stock queda en 5 y se genera una alerta. Si se repite la salida, la respuesta es `400` con `Stock insuficiente para la salida`.

## Endpoints

| Método y ruta | Función | Quién puede usarlo |
|---|---|---|
| `GET /api/health` | Estado del servicio | Público |
| `POST /api/usuarios` | Crear usuario | Público |
| `POST /api/auth/login` | Obtener el token | Público |
| `GET /api/usuarios/me` | Usuario actual | Autenticado |
| `PUT /api/usuarios/{id}/rol` | Cambiar rol | Administrador |
| `DELETE /api/usuarios/{id}` | Desactivar usuario | Administrador |
| `POST /api/productos` | Crear producto | Administrador, operador |
| `GET /api/productos` | Listar productos | Autenticado |
| `GET /api/productos/{id}` | Consultar producto | Autenticado |
| `PUT /api/productos/{id}` | Actualizar datos generales | Administrador |
| `POST /api/movimientos/entrada` | Registrar entrada | Administrador, operador |
| `POST /api/movimientos/salida` | Registrar salida | Administrador, operador |
| `GET /api/inventario/{id}` | Consultar existencias | Autenticado |
| `GET /api/productos/{id}/historial` | Historial, con filtro por fechas | Autenticado |
| `GET /api/productos/{id}/alertas` | Alertas de stock mínimo | Autenticado |
| `GET /api/reportes/inventario` | Reporte en JSON | Autenticado |

## Pruebas

```bash
pytest tests/unit/ --cov=src --cov-report=term-missing
```

Son 39 pruebas y pasan todas, con 92 % de cobertura de líneas en `src`. Usan SQLite en memoria. GitHub Actions las corre en cada push a `main` y `develop`, y en los pull requests hacia `main`.

## Estructura

```text
src/
├── api/routes/     endpoints
├── services/       reglas de negocio
├── repositories/   consultas a la base de datos
├── models/         tablas de SQLAlchemy
├── schemas/        entrada y salida con Pydantic
├── security/       JWT, contraseñas y roles
├── exceptions/     errores del dominio
└── core/           configuración y base de datos
tests/unit/         pruebas
```

## Alcance

- Es un proyecto académico y se ejecuta en local.
- El registro de usuarios es público y permite elegir el rol, para facilitar las pruebas del curso. Antes de exponer la API habría que restringirlo.
- El reporte usa el stock actual; `fecha_corte` es solo informativa.
- La base de datos es SQLite y se cambia con `DATABASE_URL`. Otra base necesita su propio driver y no se ha probado.
