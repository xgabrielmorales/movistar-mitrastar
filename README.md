# Router Movistar MitraStar (SDK y CLI)

SDK y CLI en Python para administrar el router de fibra **Movistar MitraStar GPT-2742GX4X5v6** (firmware `GL_g2.5_100XNT0b23_2`) desde su panel avanzado. No es un API: el SDK lee las páginas HTML del panel y envía sus mismos formularios.

<div align="center">
  <img src="assets/router.webp" alt="Router Movistar MitraStar GPT-2742GX4X5v6" width="240">
</div>

> [!NOTE]
> Proyecto no oficial, sin relación con Movistar, Telefónica ni MitraStar.

> [!CAUTION]
> Úsalo bajo tu propia responsabilidad. No me hago responsable de daños en tu equipo, pérdida de conexión ni de problemas legales o con tu operador derivados de su uso. Actúa solo sobre routers que estés autorizado a administrar.

## Compatibilidad

Probado únicamente en un router de **Movistar Colombia** (el modelo indicado arriba). Nunca se ha probado en otro modelo y se desconoce por completo si funciona en ellos. Las experiencias en otros modelos son bienvenidas.

## Pruebalo

Crea un `.env` con las siguientes variables en la raíz del repositorio:

| Variable            | Requerida | Uso                                                          |
| ------------------- | --------- | ------------------------------------------------------------ |
| `ROUTER_PASSWORD`   | sí        | Contraseña del panel (la que está en la etiqueta del router) |
| `ROUTER_BASE_URL`   | no        | Por defecto `https://192.168.1.1:8000` (IP de fábrica)       |
| `ROUTER_BACKUP_KEY` | no        | Clave de cifrado del backup. No se incluye                   |

Sin `ROUTER_BACKUP_KEY` no funcionan `credentials`, `opah`, `backup decrypt` ni `backup encrypt`; el resto no la necesita.

Luego ejecuta:

```bash
uv sync
uv run router --help
uv run router overview
```

## Uso

Los comandos que modifican **se simulan** por defecto; añade `--apply` para enviarlos. `--help` está en cada nivel y `--json` da salida para scripts.

```bash
uv run router status
uv run router ports open 8443 10.10.10.50 --internal-port 443           # simula
uv run router ports open 8443 10.10.10.50 --internal-port 443 --apply   # aplica
```

<div align="center">
  <img src="assets/help.webp" alt="Salida de uv run router --help con todos los comandos disponibles" width="800">
</div>

Qué puedes hacer y qué no con cada área en [docs/capacidades.md](docs/capacidades.md). Cómo funciona el equipo por dentro (persistencia, backup, gestión remota del ISP) en [docs/router.md](docs/router.md).

## Como librería

```python
from ipaddress import IPv4Address
from router import RouterClient, RouterSettings

with RouterClient(settings=RouterSettings.from_environment()) as router:
    print(router.status.get().firmware)
    router.dns.set_servers(primary=IPv4Address("1.1.1.1"))
```

`RouterClient(..., dry_run=True)` valida y construye cada cambio sin enviarlo.

## Desarrollo

`src/router/` es el SDK y `src/cli/` la CLI (la CLI importa del SDK, nunca al revés).

```bash
uv run zuban check --strict src/
```
