# El router por dentro

Lo que hay que saber del equipo para entender qué permite el SDK, qué persiste y qué no. Describe **cómo funciona el aparato**, no credenciales concretas (esas salen del backup con `credentials`).

Las direcciones de ejemplo asumen la LAN por defecto de fábrica `192.168.1.0/24`.

## El equipo y la plataforma

- Modelo **MitraStar GPT-2742GX4X5v6**, GPON (fibra), firmware de la familia `GL_g2.5_…`.
- Plataforma **MitraStar/Zyxel CCC** (Common Configuration Center): tres daemons (`ccc_mr`, `ccc_das`, `ccc_be`) leen y aplican la configuración.
- La config viva se genera en cada arranque desde una partición de flash (`romfile`) hacia `/var/pdm/config.xml`.

## Accesos

- **Panel web**: HTTPS en el puerto `8000`, con certificado autofirmado de fábrica. El SDK fija su huella (la detecta sola) para notar suplantaciones. Hay **dos paneles** distintos (ver abajo).
- **Shell root por SSH**: el router escucha SSH en el puerto `22`. Pasar un comando directo salta la CLI restringida y cae en una **shell como root** (`uid=0`):

  ```sh
  ssh <cuenta>@192.168.1.1 /bin/sh
  ```

  Sirve cualquier cuenta local válida; la contraseña es la del panel. La clave de host **no es persistente** (se regenera en cada reinicio), así que conéctate con `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null` en vez de fijarla en `known_hosts`. Desde la shell se lee y modifica todo en tiempo de ejecución, pero nada de eso persiste (ver [Qué persiste y qué no](#qué-persiste-y-qué-no)).

### Dos paneles web

Conviven **dos interfaces web** en el mismo puerto `8000`, cada una con su propio login:

| Interfaz                         | URL de acceso                                    | Entras con                    | Alcance                                                                                          |
| -------------------------------- | ------------------------------------------------ | ----------------------------- | ------------------------------------------------------------------------------------------------ |
| Panel MitraStar (del fabricante) | `https://192.168.1.1:8000/cgi-bin/logIn_mhs.cgi` | solo la contraseña de `admin` | **Completo**: incluye el modo avanzado (`indexmain.cgi`) con todo el árbol. Es el que usa el SDK |
| UI de Movistar ("Sophia")        | `https://192.168.1.1:8000/cgi-bin/login.cgi`     | usuario **y** contraseña      | **Limitada**: orientada al usuario final, con muchas menos opciones                              |

(Con la LAN por defecto `192.168.1.1`; ajusta la IP si cambiaste la red. La UI Movistar redirige a `html_sophia/sophia_index.asp` tras el login.)

El SDK apunta siempre al panel MitraStar porque es el completo. La UI de Movistar valida `md5(usuario:contraseña)` y está pensada para la cuenta de operador (**admin**): las cuentas de superusuario (`1234`, `stc`) no entran por ahí — su vía es la shell root por SSH. Dentro del panel MitraStar, además, algunas secciones están limitadas para `admin` y piden una cuenta de privilegio total o SSH.

## El backup: la llave maestra

El backup (`romfile.cfg`) contiene **toda** la configuración en claro una vez descifrado, y es la vía para leer cualquier credencial o cambiar lo que el panel no expone.

- Es un contenedor **OpenSSL AES-256-CBC "salted"** (empieza por `Salted__`), con derivación de clave MD5.
- La clave es un **secreto de fabricante** compartido por estos equipos. El SDK **no la incluye**: la lee de `ROUTER_BACKUP_KEY`. No protege frente a quien tenga el fichero: la seguridad del backup depende de dónde lo guardes.
- Editar el XML y restaurar es la **única vía de cambio permanente limpia** para ajustes que el firmware solo acepta por configuración. Restaurar un backup editado válido **no** provoca reset de fábrica, pero **reinicia** el router (~3 min).

El SDK automatiza descargar, descifrar, editar y recifrar (`backup`, `credentials`, `opah`).

### Conseguir las credenciales

El panel **enmascara** la contraseña PPPoE y otras, así que no se leen desde la web. Están todas en el backup descifrado. Dos vías:

- **Con el SDK:** `credentials show --reveal` extrae cuentas locales, PPPoE, claves WiFi, GPON/soporte, ACS/TR-069 y VoIP/SIP. `backup save` + `backup decrypt` dejan el `config.xml` completo para inspeccionarlo a mano.
- **Por shell root:** leer directamente la configuración viva del equipo (`/var/pdm/config.xml`).

Ambas salidas contienen **secretos en claro**: guárdalas cifradas o bórralas.

## Qué persiste y qué no

El reparto de flash explica la regla práctica: **solo persiste de forma limpia lo que sea expresable como configuración** (firewall, rutas, opciones DHCP, blacklist MAC, control parental…), porque se escribe en `romfile`.

| Ruta               | Respaldo         | ¿Persiste?                                        |
| ------------------ | ---------------- | ------------------------------------------------- |
| `/` (rootfs)       | squashfs         | Solo lectura, no editable                         |
| `/etc`, `/var`     | tmpfs (RAM)      | No: se regeneran en cada arranque                 |
| `/tmp`             | RAM              | No                                                |
| `/data`, `/app`    | jffs2 escribible | Como datos, pero **nada los ejecuta al arrancar** |
| config (`romfile`) | flash            | Sí: sembrada en la config viva al arrancar        |

Consecuencias:

- Cualquier `iptables`, proceso o fichero creado por root **desaparece al reiniciar**. Para que persista, hay que hacerlo fuera del router o expresarlo como configuración (vía backup).
- El router tiene **doble imagen** (A/B): una actualización OTA del operador flashea la inactiva y conmuta el arranque, revirtiendo cualquier cambio del rootfs.

## La limitación del DNS

Es la restricción más importante. Cambiar el DNS que reparte el router **no se mantiene**:

- Por panel o SDK se **revierte en 2-4 s**: el firmware reimpone el DNS que obtiene del operador por PPPoE.
- Editarlo en el backup se guarda, pero al arrancar el firmware lo ignora y usa el de la WAN.

Para forzar un DNS propio de verdad hay que redirigir el tráfico del puerto 53 fuera del router (p. ej. `iptables` en un equipo propio, o tu propio servidor DHCP). Apagar el servidor DHCP del router sí se mantiene (`dhcp disable`).

## Servicios expuestos

El router expone en la LAN el panel (`8000`) y SSH (`22`). Telnet está cerrado. Hay un nodo de gestión remota (`X_5067F0_RemoteMGMT`) que decide desde qué interfaz responde cada servicio.

> **Aviso.** En la configuración de fábrica, SSH, SNMP y el panel pueden quedar con el tipo "todas" sin limitarse a la LAN, a diferencia de ICMP/DNS. Eso sugiere que **podrían responder también desde la WAN**. Verifícalo desde fuera de tu red (p. ej. `nc -vz TU_IP_PUBLICA 22`) y, sobre todo, **cambia las contraseñas de fábrica**: SSH da shell root.

## Gestión remota del ISP

El equipo lleva **dos planos de gestión remota del operador siempre activos**. Asume que cualquier cambio dentro del router puede ser revisado o revertido por el operador, y vuelve a verificarlo tras un mantenimiento suyo.

### TR-069 (ACS / Motive)

El daemon `ztr69` habla con el ACS del operador: configuración, firmware y reset remotos. Es el mecanismo clásico de aprovisionamiento.

### OPAH / Azure IoT ("Open Home")

Agente de Telefónica que habla con **Azure IoT Hub** vía DPS. Es el backend de la app Movistar (Smart WiFi / control parental) y de la telemetría de red.

- **Reporta**: estaciones WiFi conectadas, speedtests, causa del último reinicio y reputación de dominios (≈ actividad DNS del hogar, con implicación de privacidad).
- **Controla** (como root): bloqueo/pausa de dispositivos (control parental) y reinicios, vía propiedades que la nube empuja al equipo.
- Un watchdog relanza el agente si se mata, así que la vía limpia de apagarlo es por **configuración**: poner `Enable=0` en el nodo OPAH del backup y restaurar. Es lo que hace `opah disable` (reversible con `opah enable`).

**Contrapartida de apagarlo:** pierdes el control parental de la app Movistar y la telemetría de soporte, y el operador puede reactivarlo por ACS u OTA. Lo más robusto es combinar el `Enable=0` con un bloqueo de salida al puerto `8883` (MQTT/TLS de Azure) **en tu propia red**, que el operador no puede deshacer.

> Los secretos de aprovisionamiento (claves de enrollment, identificadores del dispositivo) viven codificados dentro del router. No los extraigas ni los publiques.
