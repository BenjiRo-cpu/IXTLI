# Semana 4 — verificación técnica

Ejecución efectiva:30/09/2026. Periodo original18–25/09 conservado. Alcance: MVP sintético, un operador, sin activos reales ni proveedores externos.

## Resultados

- Windows:36 pruebas pasan; semana-4-windows.txt.
- Integración independiente ixtli-s4: PASSIVE_PROD offline y LAB_VERIFY contra fixture propio por Unix socket; autorizaciones cruzadas rechazadas, consentimiento independiente obligatorio; evidencia normalizada, HMAC y vigencia STALE; persistencia tras Stop/Start. Resultado:semana-4-integration.json.
- App:TCPconnect rechazado por seccomp (EPERM); UDPsocket rechazado. API/frontend accesibles desde loopback. Worker y laboratorio:sin red, probe a dirección reservada devuelve ENETUNREACH.
- Casos unitarios:activo/modo/fuente/fecha inválidos; ausencia/rotación de clave; canario ausente en SQLite/API/bitácora; retención limpia ambas copias; referencia duplicate_of; migraciónv2→v3 conserva consentimiento, sanea payload y conserva integridad/FK; regresión de exclusión/cancelación/lease.

Linux:36 pruebas pasan en contenedor sin red/raíz read-only/cap_dropALL; semana-4-linux.txt. Build frontend TypeScript/Vite aprobado. Grupo principal actualizado con volumen existente y migraciónv3; flujo autorizado/rechazado y Stop/Start comprobados en semana-4-main.json. Grupo auxiliar retirado sin borrar volúmenes; principal saludable en8080.

## Reproducción

Ejecutar scripts/init_local.py una vez. docker build --target test -t ixtli:s4-test .; docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop ALL --security-opt no-new-privileges:true ixtli:s4-test python -m pytest -q -p no:cacheprovider tests.

Laboratorio auxiliar:docker compose -p ixtli-s4 -f compose.yaml -f tests/compose.lab.yaml -f tests/compose.s4.yaml up -d --wait; python tests/verify_week4.py. Usa puerto8082 y volúmenes independientes. No usar down -v sobre el grupo principal.

Revisión académica pendiente. Las horas declaradas de residencia no acreditan desarrollo realizado en fechas históricas. Los36 tests son controles/cimientos, no el benchmark funcional de capacidades.
