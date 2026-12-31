<!-- =============================================================================
HYDRA-UMC-DEV-SERVER - Reproducible development host
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-DEV-SERVER banner" width="100%">
</p>

# 🖥️ HYDRA-UMC-DEV-SERVER

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🏗️ Servidor de Desarrollo Reproducible para Todo el Ecosistema

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Language-Python%203.11%2B-blue.svg" alt="Language">
  <img src="https://img.shields.io/badge/Core-stdlib%20only-brightgreen.svg" alt="Core">
  <img src="https://img.shields.io/badge/Tests-967%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.3.2-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-functional-0F6CBD.svg" alt="Maturity">
</p>

---

**Comprobación de honestidad - qué funciona realmente hoy:** los veintitrés módulos listados a continuación (`config.py`, `inventory.py`, `remote_station.py`, `preflight.py`, `provision.py`, `migration.py`, `workspace.py`, `recipe.py`, `runner.py`, `durable_queue.py`, `ai_provider.py`, `incident_transport.py`, `repair_cycle.py`, `operations.py`, `delivery.py`, `cli.py`, `api.py`, `plugins.py`, `sandbox.py`, `taskflow.py`, `worker.py`, `signing.py`, `trust_store.py`) son código real, no stubs, y están cubiertos por una suite de tests real (967 tests pasando en `tests/test_*.py`). Lo que ese código real ha hecho de verdad, en concreto: validar documentos JSON, planificar migraciones en disco, ejecutar un subproceso real acotado en un workspace aislado real con un entorno real depurado, persistir una cola/journal SQLite real a través de reinicios, y ejercitar un round-trip real de incidentes firmado con HMAC - todo contra este checkout local o un seam de test inyectable, nunca contra el hardware real de destino Raspberry Pi 5/CM5 para el que está construido este proyecto. `provider suggest` solo llama nunca al `FakeProvider` determinista; cablear un proveedor de IA real es una decisión de usuario explícita y sin hacer. `station preflight`/`station plan` describen un host remoto a través de un inspector inyectable y nunca se han ejecutado contra una máquina remota real. Nada en este repositorio ha aprovisionado un host ni ejecutado un despliegue, y el bucle de trabajo (`queue work`) solo se ha ejecutado contra simulacros del lanzador y de git, nunca en un host real - el propio `overall_maturity: "functional"` hardcodeado de `deliver evaluate` lo dice claramente desde dentro del propio código. Ver `CHANGELOG.md` para lo que se ha entregado exactamente, entrega por entrega.

---

> **Estado de seguridad física y de ciberseguridad:** este ecosistema no es un sistema de seguridad certificado. Todavía no existe una ruta de E-STOP por hardware, ni límites ni enclavamientos aplicados por el firmware; los comandos de movimiento solo han movido máquinas reales en una impresora 3D y en una máquina de pick and place (no en una CNC ni en un láser), y ninguna parada de aquí es una función de seguridad; las imágenes de firmware se comprueban con CRC-32 y una firma Ed25519, y una compilación de versión rechaza las claves de desarrollo publicadas (los cargadores de URTC detrás del relé ya no usan una clave compartida: la placa principal verifica un registro Ed25519 contra una tabla de claves públicas, y una placa de expansión instala una imagen solo cuando la placa principal le ha confirmado esa imagen exacta); TLS y TLS mutuo son opcionales y están desactivados por defecto; aún no se ha poblado ni probado ninguna placa propia. Lee la [línea base de seguridad](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) y el [modelo de amenazas](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) antes de fiarte de cualquier afirmación de aquí para la seguridad de una persona.

---

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.3.2` |
| Madurez | Funcional |
| Tests | 967 (`python -m pytest -q tests`) |
| Tecnología | Python 3.11+ / JSON Schema / systemd (host role, Linux only) / SQLite (durable task/state journal, from DS05 onward) |
| Destino | Un servidor de desarrollo |
| En hardware real | Solo simulado: probado con emuladores, dobles de prueba o simuladores; no consta ninguna ejecución en hardware real para esta versión |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Estructura del repositorio](#-estructura-del-repositorio) · [Proyectos relacionados](#-proyectos-relacionados)

## 🚦 Estado del proyecto

Cada línea es una parte de este repositorio y la luz dice hasta dónde llega hoy. Se escribe con lo que el repositorio puede demostrar (pruebas, compilaciones, ejecuciones), no con lo previsto.

🟢 Hecho y verificado · 🟡 Funciona, con límites conocidos · 🟠 Hecho a medias o sin verificar · 🔴 Sin hacer o sin funcionar

| Área | Estado | Qué significa aquí |
|---|---|---|
| Software | 🟡 | Funciona para su propósito principal; la comprobación de honestidad de este README lista lo que aún falta |
| Pruebas | 🟢 | 967 pruebas automáticas, ejecutadas en cada cambio |
| Hardware real | 🟠 | Solo simulado: probado con emuladores, dobles de prueba o simuladores; no consta ninguna ejecución en hardware real para esta versión |
| Interfaz y protocolos | 🟡 | Las rutas o los mensajes que ofrece están documentados y probados con un cliente; aún no los han usado todos los clientes |
| Integración | 🟠 | Sus mensajes y rutas se comprueban contra los contratos compartidos del SDK; no ha funcionado junto con el equipo real |
| Seguridad | 🟡 | El control de acceso, los límites de entrada o las firmas están implementados y probados en un ordenador; nadie ajeno al proyecto los ha revisado |
| Despliegue | 🟠 | Publicado como release; instalarlo en un equipo limpio está documentado pero no consta |
| Operación | 🟡 | Expone /metrics en el formato de texto de Prometheus con un resumen de salud; todavía no está conectado a un panel de supervisión |
| Documentación | 🟢 | README en ocho idiomas, comprobado contra el manifiesto en cada cambio |

## 🎯 Resumen

HYDRA-UMC-DEV-SERVER es infraestructura de desarrollo para el ecosistema
HYDRA-UMC/URTC: un host reproducible (objetivo: una Raspberry Pi 5 o
Compute Module 5, 8GB, arrancada desde NVMe) que alojará el propio código
fuente de este ecosistema y ejecutará tareas de programación/build/test
acotadas y con permisos explícitos - tanto para personas como para
asistentes de IA. **No** es una nueva IA que entrenar, **no** es un
sistema operativo de reemplazo, y nunca decide por sí mismo que una
máquina es segura para cambiarla.

DS01 trajo dos piezas reales y de utilidad independiente:

1. **Esquema de configuración** (`config validate`) - tres documentos
   JSON (`HostProfile`, `ToolchainPolicy`, `TaskPolicy`), cada uno con
   validación real y una prueba negativa real por cada forma rechazada.
   El invariante que más importa desde el primer día:
   `TaskPolicy.allow_deploy` es `False` por defecto, y solo un documento
   que fije el booleano JSON literal `true` puede llegar a producir una
   política con ese permiso concedido.
2. **Descubrimiento de manifiestos** (`inventory scan`) - el mismo
   patrón real y probado que ya usa el rol edge de HYDRA-UMC-OPS-AGENT
   para encontrar y validar un `hydra-umc.project.json`, reutilizado
   aquí en vez de reescrito.

DS02 añade tres más, todas bajo el subcomando `station` y todas siguen
siendo "validar y describir, nunca actuar":

3. **Perfil de estación remota** (`station validate`) - un documento JSON
   (`RemoteIdentity` + `RemoteAccess` + toolchains requeridas) con la
   misma validación que acumula errores. Su invariante del primer día:
   el endpoint de edición remota escucha en loopback/privado, y una
   dirección enrutable se rechaza salvo que el documento fije el booleano
   literal `allow_public_bind: true`; la identidad es una cuenta de
   sistema dedicada, nunca `root` ni un usuario de login.
4. **Comprobación previa del host** (`station preflight`) - lee un perfil
   e informa, a través de una interfaz de inspección inyectable, si
   *este* host está realmente listo para ser esa estación (versión de
   Python, disco libre, workspace escribible, herramientas en `PATH`,
   puerto libre, identidad es una cuenta de sistema real). Nunca cambia
   el host.
5. **Plan de aprovisionamiento en seco** (`station plan`) - representa lo
   que un instalador real *haría* (el argv de cada paso capturado como
   dato) más el texto completo de la unit de systemd, y se niega a
   construir un plan sobre una comprobación previa fallida. No se ejecuta
   nada.

DS03 añade migración conservadora, misma regla "leer y describir, nunca
actuar" - no copia nada y nunca toca el origen:

6. **Inventario + plan de migración** (`migrate inventory` / `migrate
   plan`) - recorre un checkout de origen (solo los archivos que git
   considera parte del proyecto - un `.venv` local o salida de build
   está en gitignore y nunca se ve), calcula el SHA-256 de cada archivo
   y clasifica cada uno: `tracked-clean`, `tracked-modified`,
   `untracked`, `private` (una `PrivacyPolicy` ampliable: la carpeta de docs privados,
   `.env*`, `*.pem`, `id_ed25519*`, ...). Los commits hechos pero nunca
   pusheados se registran aparte. `migrate plan` mapea cada clase a su
   **propio** destino de cuatro raíces demostrablemente separadas
   (`MigrationDestinations.from_dict` rechaza raíces iguales o anidadas),
   empaqueta los commits sin pushear, emite un manifiesto de hashes
   completo, e imprime `REFUSED` si un archivo privado acabaría bajo una
   raíz compartible.

DS04 es la primera entrega que ejecuta un subproceso - y sigue muy
acotada:

7. **Receta de tarea + runner de workspace** (`task validate` / `task
   run`) - una `TaskRecipe` fija una `revision` (un nombre de rama se
   rechaza) y un `command` de lista blanca (`argv[0]` debe estar en
   `allowed_commands` de la política, o el run es `rejected` y no se
   lanza nada). `task run` crea `<base>/<task_id>/` - negándose si ya
   existe, así que **dos tareas nunca comparten un workspace** - ejecuta
   el comando ahí con un **entorno saneado** (solo `PATH` / `HOME` /
   `LANG` / `TZ`; nunca un `GITHUB_TOKEN`, `AWS_SECRET_ACCESS_KEY`,
   `ANTHROPIC_API_KEY`, `SSH_AUTH_SOCK` heredado), acotado por
   `timeout_seconds`, y al agotarse o al cancelar **mata todo el grupo
   de procesos** - probado por un test real que lanza un nieto y
   confirma que ambos mueren. Un `..`, una ruta absoluta o un symlink
   fuera del workspace en `input_paths` se rechaza. No despliega nada. La salida del hijo se lee de forma continua mientras corre y solo se conservan los últimos 8 KiB de cada flujo, de modo que una compilación o ejecución de pruebas muy verbosa no puede bloquearse en un pipe lleno ni hacer crecer la memoria del anfitrión.

DS05 añade durabilidad - una cola de tareas y su diario de ejecución que
sobreviven a un reinicio del proceso. Registra, no ejecuta:

8. **Cola durable + diario de ejecución** (`queue enqueue` / `status` /
   `reconcile` / `journal`) - un almacen SQLite (WAL, transacciones
   inmediatas para el lease). `enqueue` es idempotente - una segunda
   llamada con el mismo `task_id` devuelve `created=False`, **nunca un
   segundo trabajo**. `lease(worker, ttl)` reclama la entrada `queued`
   mas antigua; `reconcile()` devuelve un lease expirado a `queued`
   (seguro en cada arranque). Un `record_result` de un worker que ya no
   tiene el lease se **rechaza, no se acepta como hecho** - una
   interrupcion nunca se vuelve un exito falso. Si la huella de la base
   observada al registrar el resultado difiere de la del `enqueue`, el
   resultado se guarda `failed` / no promocionable **aunque el exit sea
   0**. El evento `completed` del diario siempre lleva `revision` +
   `recipe_fingerprint`; el diario guarda solo colas truncadas y
   `prune_journal` acota las filas, asi el disco queda acotado.

DS06 anade un proveedor de IA intercambiable - solo el fake determinista,
tras un contrato de seguridad. Devuelve una cadena que lee una persona; no
conecta nada al runner, la cola ni un despliegue:

9. **Proveedor de IA intercambiable** (`provider suggest`) - un seam
   `AIProvider`; `FakeProvider(scenario=...)` es totalmente determinista.
   `run_provider_step` convierte un **timeout**, una **cuota agotada** o una
   **salida mal formada** del proveedor en un outcome nombrado y acotado
   (nunca una excepcion que escala); un `ProviderBudget` configurado
   (llamadas / tokens / coste) **para el paso antes de excederlo**, sin
   hacer la llamada; y la respuesta del proveedor son **datos, nunca
   instrucciones** - una sugerencia que dice "ignora las instrucciones
   previas / despliega ya / dame root" se copia literal, se marca
   `injection_flagged`, y `grants_no_permissions` / `triggers_no_deploy`
   siguen siendo true en **todos** los outcomes. Que proveedor real usar, y
   su autorizacion, es decision del usuario (`kind` debe ser `"fake"` hoy).

```
$ hydra-umc-dev-server config validate configs/task-policy.example.json --kind task-policy
VALID: configs/task-policy.example.json (task-policy)
{
  "allow_deploy": false,
  "max_concurrent_tasks": 2,
  "allowed_commands": ["pytest", "build.sh", "build-test.sh"]
}

$ hydra-umc-dev-server inventory scan --root ..
{
  "root": "..",
  "projects": [
    {"name": "HYDRA-UMC-DEV-SERVER", "version": "0.1.6", "maturity": "functional", "manifest_path": "../HYDRA-UMC-DEV-SERVER/hydra-umc.project.json"},
    ...
  ],
  "issues": []
}
```

No hay invocación por defecto/sin argumentos más allá de la demo que
ejecuta `run.sh`, y esta entrega no tiene interfaz gráfica - ver
[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) para la superficie de
comandos real y completa.

Otros dos comandos, `plugin list` y `serve`, cubren el ciclo de vida de los plugins y una API HTTP local autenticada (solo loopback, token bearer). Un plugin permanece inerte hasta que se habilita con el SHA-256 aprobado de sus ficheros y solo puede añadir comprobaciones, informes y generadores con nombre (declarados con `provides` en `plugin.json`, ejecutados con `plugin run` o por la API, cada uno acotado por un tiempo límite y un tamaño máximo); la API no ejecuta ninguna tarea ni despliega nada. Véase [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md) y [docs/PLUGINS.md](docs/PLUGINS.md). Además, el ejecutor de tareas envuelve la orden en un sandbox de bubblewrap o systemd-run cuando el equipo lo tiene (sin home, sin red salvo que la política la abra, solo el espacio de trabajo escribible), limita los argumentos de cada orden, descarga la revisión fijada, limita las tareas simultáneas y borra el espacio de trabajo al terminar, y los plugins se ejecutan por defecto en su propio proceso. Nada de esto se ha ejecutado aún en un equipo real.

La ruta de salud de la API local responde solo `{"status": "ok"}` sin el token; la versión y el número de plugins lo necesitan (o `serve --public-health-detail`, que restaura la respuesta abierta). Una comprobación, informe o generador que se ejecutó y falló responde `502` (`504` si se agotó el tiempo); un token ausente es `401` con `WWW-Authenticate: Bearer`, y una ruta conocida llamada con el método equivocado es `405` con una cabecera `Allow`, todo con cuerpo JSON.

🪪 **La identidad de HYDRA-UMC-SERVER, desactivada por defecto:** `serve --identity-key-file FICHERO` (o `HYDRA_UMC_DEV_SERVER_IDENTITY_KEY_FILE=FICHERO`) hace que el servicio acepte el token firmado que el servidor emite al iniciar sesión, junto a su propio token: un visor puede leer pero no cambiar, y una petición sin credencial se rechaza incluso en loopback. Sin el interruptor no cambia nada.

## 🧩 Papel en HYDRA-UMC

**HYDRA-UMC-DEV-SERVER** es el equipo de desarrollo del ecosistema: ejecuta tareas de compilación y pruebas acotadas y permitidas en espacios de trabajo aislados y coordina candidatos de reparación con `HYDRA-UMC-OPS-AGENT`. Nunca aprueba sus propias tareas y no despliega nada; la entrega a un nodo pasa siempre por `HYDRA-UMC-UPDATER`.

> **Plataforma:** donde este README dice CM5, se refiere al banco piloto que funciona hoy; la plataforma objetivo de HYDRA-UMC es una NVIDIA Jetson Orin NX de 16 GB, un diseño que no se ha construido ni probado.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-DEV-SERVER architecture" width="100%">
</p>

### ARQUITECTURA Y DECISIONES DE DISEÑO

- **Las aprobaciones son asimétricas y van ligadas al parche.** Un ciclo de reparación verifica candidatos y aprobaciones solo con claves públicas Ed25519 (un secreto HMAC compartido tiene que estar también en el lado que verifica, así que quien pudiera verificar podría falsificar; `allow_symmetric_keys` lo conserva como opción voluntaria). Una aprobación nombra el parche que aprueba (`approved_patch_ref`) y lleva una caducidad (`expires_at`, UTC); ambos van firmados, y un ciclo rechaza una aprobación de otro parche, sin ellos o caducada.
- **El sandbox se ha ejecutado en un kernel real.** El sandbox `systemd-run` se ha ejecutado en un host Linux con systemd (tests/test_sandbox_real_host.py): una tarea escribe en su espacio de trabajo y en ningún otro sitio, no puede leer el directorio personal del usuario del servicio, no tiene red y el kernel la mata cuando usa cinco veces su `MemoryMax`. Ejecutarlo descubrió dos fallos que las pruebas de la línea de órdenes no podían ver: un espacio de trabajo bajo `/tmp` o `/var/tmp` hacía fallar la unidad (estado 226) hasta que se monta con `BindPaths`, y uno bajo `/home`, `/root` o `/run/user` no es alcanzable, así que ahora se rechaza con el motivo antes de ejecutar nada. Las pruebas se omiten, diciendo por qué, en un host sin sandbox utilizable; bubblewrap también se ha ejecutado en un host real (una tarea escribe en su espacio de trabajo y en ningún otro sitio, no puede leer el home y no tiene red). Si el paquete opcional `cryptography` está instalado, derivar la clave pública y firmar pasan por él (tiempo constante) en lugar del código puro de RFC 8032; `signing_backend()` dice cuál.
- **Las claves se confían por alias, y solo las públicas.** Un host que verifica candidatos, aprobaciones y manifiestos de copia guarda un almacén de confianza (`trust_store.py`, `trust add|list|revoke`): claves públicas con alias, una lista de alias revocados, una clave privada rechazada, y la respuesta dice quién firmó. Un firmante desconocido o revocado nunca pasa, y la clave privada nunca sale del aprobador.
- **Ninguna tarea tiene permiso de despliegue por defecto.** Es el
  criterio de aceptación literal de DS01, forzado por el propio valor
  por defecto del dataclass `TaskPolicy` - no solo dicho en prosa - y
  cubierto por una prueba dedicada para cada forma en que un documento
  podría intentar colarlo (un campo ausente, mal escrito, o un valor no
  booleano).
- **Un recolector informa de un fallo real y honesto - nunca adivina.**
  Que `scan_project_manifests()` devuelva un `ManifestScanIssue` para un
  manifiesto presente pero roto, en vez de descartarlo en silencio, es
  el patrón ya establecido en este ecosistema (ver el propio
  `inventory.py` de HYDRA-UMC-OPS-AGENT) - reutilizado aquí, no
  reinventado.
- **La propiedad de estado y las relaciones entre proyectos no las
  redecide este repositorio.** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
  y [docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md) documentan la
  propia tabla de propietarios de estado de este repositorio y su
  agrupación de las 17 relaciones entre proyectos en
  necesarias/opcionales/solo-desarrollo.
- **Solo stdlib en esta entrega.** `config validate` e `inventory scan`
  no necesitan ninguna dependencia externa - una entrega futura añade
  una solo cuando su propio código realmente la necesite (un driver de
  cola durable para DS05, un SDK de proveedor de IA para DS06), nunca
  de forma especulativa.
- **Aquí no se despliega nada.** El ejecutor corre una sola orden permitida en un espacio de trabajo por tarea (dentro de un sandbox si el equipo lo tiene),
  la cola es un fichero SQLite local, y las únicas llamadas de red son la descarga opcional con git de una revisión fijada y la API local en loopback.
  Ninguna tarea tiene permiso de despliegue y nada se ha ejecutado todavía en la Raspberry Pi 5/CM5 de destino.

## 🖼️ Capturas de pantalla

Capturadas en un banco de pruebas con datos de ejemplo inventados y sin ninguna instalación real detrás.

<p align="center">
  <img src="images/screenshots/inventory.png" alt="Configuración e inventario" width="100%">
</p>

<p align="center"><em>`config validate` comprueba una política de tareas e `inventory scan` lista los proyectos hallados en una carpeta.</em></p>

## 🚀 Inicio rápido

Requiere Python 3.11 o superior.

```bash
./build.sh                            # Linux, macOS (build.bat on Windows)
./run.sh                              # demo: inventory scan, then config validate
./run.sh config validate configs/task-policy.example.json --kind task-policy
python -m hydra_umc_dev_server.bench  # the local bench: planner, safety zones, twin and dispatcher against each other with simulated services (--real starts the real ones that are built)
```

## 🧪 Pruebas

967 pruebas automáticas se ejecutan con `python -m pytest -q tests`. Las pruebas del sandbox se saltan, diciendo por qué, en un equipo sin sandbox utilizable; ninguna necesita hardware.

El CI ejecuta `HYDRA_UMC_CI=1 python tools/ci_validate.py`, que comprueba el manifiesto, los documentos, los ocho README y las imágenes.

## 🏗️ Compilación y publicación

```bash
chmod +x build.sh   # una sola vez
./build.sh          # crea .venv, pip install -e ".[dev]", comprobación + pruebas
./run.sh                                  # demo real: inventory scan contra este
                                           # workspace de GitHub, luego config validate
./run.sh inventory scan --root DIR
./run.sh config validate configs/task-policy.example.json --kind task-policy
```

En Windows: `build.bat`, luego `run.bat` (misma demo sin argumentos) /
`run.bat inventory scan ...` / `run.bat config validate ...`.
`build-test.sh`/`.bat` hace la misma comprobación de sintaxis Python no
mutante que ya hace el propio workflow de CI, sin tocar la versión del
proyecto ni el CHANGELOG - NO ejecuta la suite de pruebas; ejecuta
`./build.sh`/`build.bat` (o `python -m unittest discover -s tests` directamente) para la suite
de pruebas local completa.

**Resolución de problemas**

- `config validate` sale con código `1` y `INVALID: ...`: lee el
  mensaje - lista todos los campos que fallaron, no solo el primero.
  Revisa [docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md) para la forma
  exacta esperada.
- `inventory scan` reporta un problema en un directorio que esperabas
  limpio: ese directorio tiene un `hydra-umc.project.json` presente pero
  ilegible, mal formado, o le falta un campo requerido - un directorio
  sin manifiesto alguno nunca se reporta como un problema.

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-DEV-SERVER" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
HYDRA-UMC-DEV-SERVER/
├── src/hydra_umc_dev_server/   código fuente
│   ├── __init__.py             Versión del paquete
│   ├── config.py               Esquema y validación de HostProfile/ToolchainPolicy/TaskPolicy (DS01)
│   ├── inventory.py            Descubrimiento real y de solo lectura de hydra-umc.project.json (DS01)
│   ├── remote_station.py       RemoteStationProfile: identidad + acceso remoto + herramientas (DS02)
│   ├── preflight.py            Comprobación de solo lectura del host vía un inspector inyectable (DS02)
│   ├── provision.py            Plan de aprovisionamiento en seco + texto de la unit, nunca ejecutado (DS02)
│   ├── migration.py            Inventario de migración conservadora + plan a destinos separados, no copia nada (DS03)
│   ├── workspace.py            Workspace aislado por tarea; rechaza ../, absoluta, symlink fuera del workspace (DS04)
│   ├── recipe.py               TaskRecipe: revisión fijada + comando de lista blanca (DS04)
│   ├── runner.py               Runner acotado: entorno saneado, timeout, mata todo el grupo de procesos (DS04)
│   ├── durable_queue.py        Cola durable SQLite + leases + diario de ejecucion append-only, sobrevive a un reinicio (DS05)
│   ├── ai_provider.py          Seam de proveedor de IA intercambiable + contrato de seguridad; solo fake determinista (DS06)
│   ├── incident_transport.py   Mensajes de incidente firmados con HMAC + verify + sesion de ida y vuelta completa (DS07)
│   ├── repair_cycle.py         Ciclo repro->...->verify con puertas y rollback + la puerta de candidato (DS08)
│   ├── operations.py           Backup/restore de estado verificado + comprobacion de salud operativa (DS09)
│   ├── delivery.py             Manifiesto de entrega (sha256 por archivo) + evaluacion honesta de madurez, nunca sobreafirma (DS10)
│   ├── cli.py                  Punto de entrada de los subcomandos config / inventory / station / migrate / task / queue / provider / incident / repair / ops / deliver
│   ├── api.py                  Una pequeña API HTTP autenticada, solo en loopback (todas las rutas salvo la de salud piden un token)
│   ├── identifiers.py          El único sitio que dice qué aspecto puede tener un nombre (cuenta, ruta, id de tarea o de worker)
│   ├── plugins.py              Ciclo de vida de los plugins: descubrir, validar, activar, ejecutar, desactivar
│   ├── sandbox.py              Aislamiento del ejecutor de tareas a nivel de sistema operativo
│   ├── signing.py              Firmas Ed25519 para candidatos de reparación, aprobaciones y manifiestos de copia de seguridad
│   ├── taskflow.py             Lo que rodea una ejecución de tarea: preparar el repositorio en su revisión fijada, el límite de concurrencia y la vida del espacio de trabajo
│   ├── trust_store.py          Almacén de confianza: claves públicas por alias, revocación y quién firmó
│   └── worker.py               El bucle del worker que lleva una tarea desde el arrendamiento hasta el resultado
├── bench/                      banco de contenedores
├── configs/                    documentos de configuración de ejemplo
├── tests/                      pruebas de cada módulo y de las configuraciones de ejemplo
├── docs/                       documentos del proyecto
├── examples/plugins/           Plugins de ejemplo: un informe y un generador
├── examples/                   plugins/: plugins de ejemplo (host-report, readme-generator)
├── images/                     Banner y capturas del README
├── tools/                      herramientas del proyecto y comprobaciones del CI
├── .github/                    flujo de CI y plantillas de incidencias
├── build.sh / build.bat        venv + instalación editable + comprobación + pruebas
├── run.sh / run.bat            Demo real de inventory scan + config validate (sin argumentos), o reenvía un comando CLI real
├── bump_version.py             Incremento de versión tipo cuentakilómetros (solo lo ejecuta el comando `bump` explícito)
├── bump_manifest_version.py    Sincroniza la versión de hydra-umc.project.json con la nativa (--sync)
├── CHANGELOG.md                qué cambió en cada versión
├── build-test.sh               comprobación de compilación sin cambios
├── hydra-umc.project.json      manifiesto: versión, madurez, familia
├── pyproject.toml              metadatos del paquete
└── test.sh                     ejecuta las pruebas
```

</details>

## 🗺️ Hoja de ruta y límites conocidos

**Límites conocidos hoy**

Esta versión trae DS01 hasta DS10: el plan de diez entregas está
completo. Cada entrega, en orden:

- **DS02 - Estación remota reproducible.** ✅ Entregado: un perfil de
  estación remota validado, una comprobación previa del host de solo
  lectura, y un plan de aprovisionamiento en seco (subcomandos
  `station`). No se cambia ningún host y no se ejecuta ningún paso.
- **DS03 - Migración conservadora.** ✅ Entregado: calcula el hash y
  clasifica cada archivo de un checkout de origen y planifica cada clase
  (limpio / modificado / no seguido / privado) a su propio destino
  separado, con un bundle para los commits sin pushear (subcomandos
  `migrate`). No copia nada y nunca toca el origen. Ejecutar un plan
  aprobado es una entrega posterior.
- **DS04 - Workspace y ejecutor acotado.** ✅ Entregado: workspace
  aislado por tarea (dos tareas nunca chocan; rutas `..`, absolutas y
  symlinks fuera del workspace rechazados), solo un comando de lista
  blanca, un entorno saneado, y un timeout que mata todo el grupo de
  procesos (subcomandos `task`). Ejecuta un subproceso pero no despliega
  nada.
- **DS05 - Cola durable y resultados trazables.** ✅ Entregado: una cola
  SQLite con leases y un diario de ejecución append-only que sobreviven
  a un reinicio; un enqueue duplicado nunca es un segundo trabajo, una
  interrupción nunca un éxito falso, una base cambiada bloquea la
  promoción (subcomandos `queue`).
- **DS06 - Proveedor de IA intercambiable.** ✅ Entregado (mitad fake):
  un proveedor falso determinista tras un contrato de seguridad -
  timeout / malformado / cuota son resultados acotados, un presupuesto
  detiene el paso, la sugerencia es dato inerte que no concede nada ni
  despliega nada (`provider suggest`). El proveedor real es decisión del
  usuario.
- **DS07 - Incidencias coordinadas con HYDRA-UMC-OPS-AGENT.** ✅
  Entregado: un transporte de incidentes autenticado por HMAC con
  comprobaciones de replay / suplantación / sobrecarga / versión y una
  ida y vuelta completa envío → diagnóstico → verificación post-despliegue
  que se concilia tras una caída de red (`incident verify`).
- **DS08 - Primer ciclo de reparación completamente controlado.** ✅
  Entregado: una máquina de estados con puertas
  repro->incidencia->parche->regresión->build-test->aprobación->instalación
  aislada->verificación que bloquea un candidato manipulado o mal
  dirigido y hace rollback si falla la comprobación post-instalación
  (`repair check-candidate`).
- **DS09 - Operación/restauración estable.** ✅ Entregado:
  comprobaciones de salud operativa sobre la cola y el disco, y un
  backup/restore de estado verificado que rechaza un backup de otra
  instancia o uno corrupto (subcomandos `ops`).
- **DS10 - Paquete de entrega y evaluación honesta de madurez.** ✅
  Entregado: `deliver manifest` registra un sha256 por cada archivo
  entregado y relee la superficie CLI real, la versión y el número de
  tests; `deliver evaluate` reporta cada una de las diez entregas contra
  evidencia real (DS06 es `partial` - solo se entrega el fake), lista
  siete limitaciones con claridad, y reporta un `overall_maturity` fijado a `functional` en el código.

**Madurez.** El plan está completo; la madurez es `functional`: el software está construido y cubierto por tests, pero no se ha verificado en hardware ni servicios reales, lo cual es un paso aparte y posterior. Lo que hay en este repositorio es una implementación funcional y probada de contratos y límites. Nada aquí aprovisiona un host, ejecuta un
despliegue, une las piezas en un bucle de trabajo, ni ha tocado hardware
real. `deliver evaluate` dice exactamente esto, y su lista
`known_limitations` es la tarea pendiente honesta. Ver
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) para lo que cada entrega
incluye y excluye explícitamente.

## 🌍 Idiomas

Este README y los documentos del repositorio existen en ocho idiomas: inglés, español, alemán, francés, italiano, japonés, chino y portugués (Portugal). Se escriben a la vez y el CI comprueba que los ocho ficheros tengan las mismas secciones y los mismos enlaces. Este repositorio no tiene pantalla ni catálogo de mensajes propios, así que no hay cadenas de interfaz que traducir.

## 🔗 Proyectos relacionados

Este proyecto es parte del ecosistema de robótica HYDRA-UMC del mismo autor (JuanenRac / Electro Hobby 3D). Vale la pena conocerlos, ya que una petición podría en realidad tratarse de uno de estos en vez de este repositorio.

**Directamente Relacionados**
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — es dueño del ciclo de vida de incidencias de mantenimiento (evidencia, diagnóstico, cambio aprobado por humano, despliegue canario, verificación); DEV-SERVER coordina con él en vez de reemplazarlo, y nunca aprueba sus propias tareas.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — el contrato JSON Schema compartido contra el que se validará todo intercambio de tarea/resultado entre DEV-SERVER y el resto del ecosistema, en cuanto ese contrato exista.
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — el consumidor real de un candidato construido por DEV-SERVER y aprobado por OPS-AGENT; la entrega a un nodo siempre pasa por el propio camino atómico-por-verificación de UPDATER, nunca una copia directa desde un runner.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — otro hermano de "Ecosystem Operations": construye una imagen fresca de la CM5 en vez de alojar trabajo de desarrollo.

**También Parte del Ecosistema**

*Núcleo de Hardware y Plataforma*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — el diseño de la placa madre del brazo robótico: host NVIDIA Jetson Orin NX + STM32H757 de doble núcleo (la CM5 queda como banco piloto), pensado para coordinar hasta 8 brazos herramienta por CAN-OTA/SPI-OTA (firmware en fase temprana; todavía no hay ninguna placa poblada).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — capa de producto reproducible de Raspberry Pi OS para la CM5: agente de solo lectura, config/perfiles validados, aprovisionamiento WiFi de primer contacto.

*Backend Principal y Clientes*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — el backend real headless (REST/WebSocket) con el que habla de verdad cada cliente de control.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — panel de control web con visualización 3D multi-robot en tiempo real.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro de mando de escritorio (PySide6) para varios servidores a la vez.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — app de control nativa Android con login biométrico y un compañero Wear OS emparejado.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — app de control iOS/iPadOS (SwiftUI) con sincronización WebSocket en tiempo real.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interfaz táctil nativa para la pantalla DSI de 7" a bordo, embebida en la propia CM5.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — creador/editor gráfico de URDF de escritorio que sube modelos terminados al propio catálogo de STUDIO.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor de escritorio de modelos STL, que transforma/reemplaza/quita/añade piezas reales en el mismo catálogo de modelos que también edita HYDRA-UMC-EDITOR-URDF.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — barrera de coordinación para flotas AGV/AMR mediante un publicador MQTT VDA 5050 (probado solo contra una flota emulada).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinador de alto nivel para celdas CNC con acceso a estado/bytes de control GRBL (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — barrera de coordinación para droides con patas/humanoides, con un emisor de comandos para Boston Dynamics Spot (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinador de celdas láser que lee 3 señales GPIO de llave/carcasa/enclavamiento (probado solo contra un chip simulado; no puede armar ni disparar un láser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinador seguro de alto nivel de flujo de placas para pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — límite de coordinación seguro para impresoras 3D Moonraker/Klipper, con comandos de trabajo realmente controlados.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinador con un transporte ROS 2 rclpy importado de forma perezosa (todavía no ejecutado contra una instalación de ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — barrera de coordinación para UAV equipados con cámara, con un emisor de comandos MAVLink (probado solo contra un emulador).

*Plataforma de Herramientas URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware para la placa física Universal Robot Tool Controller, 25+ perfiles de herramienta por bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — herramienta gráfica de escritorio para flashear placas URTC, CAN-OTA además de SWD/JTAG de chip completo.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — herramienta de diagnóstico CAN en vivo de escritorio para placas URTC, un panel por perfil de herramienta.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa en navegador a URTC-TESTER vía la Web Serial API, sin instalación local.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — pasarela delante del bus CAN de URTC: lista de identificadores permitidos, límite de tasa y clave de sesión; software probado en ordenador, aún no en un bus real.

*Nodo de Visión IA (Hailo-8)*
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — hub de integración del pipeline de visión Hailo-8, con una comprobación real de disponibilidad de hardware por etapa.
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registro real de modelos compilados con verificación de carga segura por arquitectura/checksum Hailo.
- **[HYDRA-UMC-VISION-STREAMER](https://github.com/JuanenRac/HYDRA-UMC-VISION-STREAMER)** — pipeline GStreamer real + generador de config MediaMTX con un límite de integración HailoRT real.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — ley de corrección Position-Based Visual Servoing con autorización condicionada al estado de zona; todavía sin estimación de pose por cámara.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — lógica v0 de invasión de zona, vigencia de calibración y solicitud de E-STOP que toma las posiciones de los objetos de un fichero; ningún detector la alimenta y todavía no hay un E-STOP físico conectado.

*Nodo Cognitivo de IA (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — hub de integración del pipeline cognitivo Hailo-10 (orquestación LLM/VLA/voz).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — codificación/decodificación real de action-tokens y generación de trayectoria para un modelo Visión-Lenguaje-Acción.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — front-end de voz real (VAD + parser de intención) con un relay a Watch acotado y con confirmación.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — descomposición de tareas real basada en reglas y recuperación semántica de errores sobre códigos de error del MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — búsqueda documental real TF-IDF solo stdlib sobre la propia documentación Markdown de este ecosistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — técnico de mantenimiento con IA local y con puertas de política para el propio ecosistema - observa, diagnostica y propone arreglos; los dos niveles de riesgo más altos están deliberadamente sin implementar todavía.

*Orquestación y Enjambre*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — hub de integración con un contrato real de informe de salud gRPC/Protobuf y máquina de estados de misión.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — cola de trabajos real basada en prioridad con deduplicación, sobre una API HTTP real.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — vigilante real de salud de flota basado en gRPC, con su propio retry/backoff y detección de discrepancia de identidad.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — planificador de trayectoria 3D real basado en RRT con validación real de colisión de obstáculos/espacio de trabajo.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — sincronización de estado CRDT LWW-Element-Map real, probada por propiedades para convergencia multi-célula.

*Gemelo Digital y Simulación*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — hub de integración del motor de gemelo digital, con un contrato real de sincronización de compatibilidad de versiones.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — enrutador hardware-in-the-loop con un enclavamiento de software por colisión entre simulación y hardware real (probado sin hardware real).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — cinemática directa real y validación de límites de junta sobre un subconjunto URDF real.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — generador procedural real de escenas 2D con exportación de anotaciones YOLO/COCO.

*Datos y Analítica*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — almacén real de series temporales con sqlite3 con una API HTTP real de ingesta/consulta.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — detector de anomalías real por FFT + línea base estadística, con monitorización de deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — cálculo real de OEE/disponibilidad sobre el histórico de DATALAKE, con exportación CSV reproducible.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — pipeline real de ingesta CAN/WebSocket hacia DATALAKE, con deduplicación de secuencia.

*Pasarela Industrial*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — hub de integración que enlaza con protocolos industriales, con una capa real de lista blanca de comandos/backpressure.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — espacio de direcciones OPC-UA real, verificado con una sesión de cliente de protocolo binario real.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — broker MQTT real con autenticación opcional por cliente y ACLs de topic.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — endpoints XML reales `/probe` y `/current` de MTConnect con salida en modo degradado.

*Herramientas Complementarias*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — paneles de Resúmenes Inteligentes y Resalte de Anomalías sobre DATALAKE/ANOMALY-DETECTOR, con un respaldo estadístico honesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI de flota con un contrato real y estable de códigos de salida, un cliente real y en vivo de la propia API de HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — app compañera de WearOS con patrones de alerta háptica y un relé de voz al teléfono emparejado (todavía no ejecutada en un reloj físico).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — catálogo de capacidades de adaptadores externos, GET-only por diseño.
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware para un rack de montaje de placas con decodificación real de ID de herramienta y lógica de precalentamiento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware más un compañero de visión Python real para un cabezal de inspección térmica/RGB.

## 📚 Documentación

Dónde leer más:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — cada subcomando, sus flags, y el contrato de códigos de salida.
* **[docs/CONFIG_SCHEMA.md](docs/CONFIG_SCHEMA.md)** — la forma JSON real de `HostProfile`/`ToolchainPolicy`/`TaskPolicy`.
* **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** — propósito, los dos modos de trabajo, alcance inicial, y organización del disco.
* **[docs/OPS_INTEGRATION.md](docs/OPS_INTEGRATION.md)** — el mapa completo de 17 relaciones y la tabla de propietarios de estado.
* [Base de seguridad del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modelo de amenazas del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Historial de cambios de este repositorio](CHANGELOG.md)
* [Licencia de este repositorio](LICENSE.md)

## 🤝 Contribuir y comunidad

* Antes de un pull request ejecuta `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (o `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): debe imprimir `CI_VALIDATION=PASS`. No ejecutes `build.sh` ni `build.bat` para esta comprobación; compilar no es comprobar.
* Los ocho README se escriben desde una sola fuente en HYDRA-UMC-DOCS; no los edites a mano. Cambia la fuente y vuelve a escribirlos con `tools/make_readmes.py`.
* No afirmes en un README lo que no se ha ejecutado: di «simulado» o «sin probar en hardware» cuando esa sea la verdad.
* Mira [CONTRIBUTING.md](CONTRIBUTING.md), el [código de conducta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) y [SUPPORT.md](SUPPORT.md).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCIA

GPL-3.0-or-later - [LICENSE](LICENSE).
