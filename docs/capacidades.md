# Qué puedes hacer (y qué no)

Qué permite el SDK por cada área y dónde están los límites, en palabras. Para los argumentos exactos de cada comando, usa `--help`. Para entender _por qué_ existen algunos límites, ver [router.md](router.md).

Los comandos que modifican se **simulan** por defecto; se envían con `--apply`.

## Consultar (solo lectura)

| Comando    | Qué ves                                                                            |
| ---------- | ---------------------------------------------------------------------------------- |
| `overview` | Informe completo del equipo con **avisos de seguridad** (WPS, UPnP, puertos, DNS…) |
| `status`   | Modelo, firmware, estado WAN, CPU, memoria y puertos LAN                           |
| `devices`  | Dispositivos conectados (nombre, IP, MAC, cable/WiFi)                              |
| `stations` | Clientes WiFi con señal (RSSI) y velocidad                                         |

## Configurar

| Área           | Qué puedes hacer                                                           | Límites y cuidado                                                                                             |
| -------------- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **DNS**        | Fijar el DNS que reparte: manual, del proveedor o el propio router         | ⚠️ El firmware lo **revierte en 2-4 s**: en la práctica no se mantiene. Para forzarlo, hazlo fuera del router |
| **LAN**        | Cambiar la IP y la máscara del router                                      | **Corta la red**: reconéctate en la IP nueva y actualiza `ROUTER_BASE_URL`. Rechaza IPs inválidas             |
| **DHCP**       | Encender/apagar el servidor y fijar rango y lease                          | Apagarlo **sí persiste** tras reiniciar. Con él apagado, las reservas dejan de aplicarse                      |
| **Reservas**   | IP fija por MAC, borrarlas y activar/desactivar todas                      | Máximo **8**. Solo surten efecto con el DHCP encendido                                                        |
| **Puertos**    | Abrir, cerrar, activar y desactivar reglas NAT (y rangos)                  | Máximo **80**. Reserva 22, 5060, 7547 y 8000. Sin rangos solapados                                            |
| **DMZ**        | Exponer un equipo entero a internet, o desactivarla                        | Un solo host a la vez                                                                                         |
| **WiFi**       | Nombre, canal, clave, encendido u ocultación de la red principal por banda | **Corta el WiFi** (el cambio no se confirma). No gestiona redes adicionales (_More AP_) ni WPS                |
| **WAN**        | Pasar a monopuesto (puente) o volver a multipuesto                         | Monopuesto **deja sin internet** hasta que otro equipo levante PPPoE; multipuesto pide las credenciales       |
| **Filtro MAC** | Modo (desactivado / denegar lista / admitir solo lista) y lista por SSID   | Máximo **28** direcciones por lista                                                                           |

## Gestión remota del ISP

| Comando | Qué puedes hacer                                                | Contrapartida                                                                                    |
| ------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `opah`  | Desactivar/activar el agente OPAH (telemetría + control remoto) | **Reinicia** el router. Pierdes el control parental de la app Movistar; el ISP puede reactivarlo |

Detalle y matices en [router.md](router.md#gestión-remota-del-isp).

## Herramientas

| Comando       | Qué puedes hacer                                                                     | Cuidado                                                               |
| ------------- | ------------------------------------------------------------------------------------ | --------------------------------------------------------------------- |
| `credentials` | Extraer del backup **todas** las contraseñas (PPPoE, cuentas, WiFi, GPON, ACS, VoIP) | `--reveal` las muestra en claro: no las guardes sin cifrar            |
| `backup`      | Descargar, descifrar y recifrar la copia de configuración                            | Descifrar/cifrar van **sin** conexión y piden `ROUTER_BACKUP_KEY`     |
| `reboot`      | Reiniciar el router                                                                  | Corta la conexión                                                     |
| `restore`     | Restaurar una copia de seguridad                                                     | Reinicia (~3 min). Un backup editado válido **no** resetea de fábrica |

## Lo que el SDK NO hace

| No puede                                           | Por qué                                                            |
| -------------------------------------------------- | ------------------------------------------------------------------ |
| Cambiar el DNS de forma permanente                 | El firmware reimpone el del proveedor (ver [router.md](router.md)) |
| Gestionar redes WiFi adicionales (_More AP_) o WPS | No implementado                                                    |
| Persistir cambios hechos por root (`iptables`…)    | `/etc` y `/var` son RAM; nada en flash se auto-ejecuta al arrancar |
| Tocar el plano TR-069 ni las credenciales ACS      | Es el canal de gestión del operador                                |
