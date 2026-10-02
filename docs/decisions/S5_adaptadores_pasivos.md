# S5 — dos adaptadores pasivos sobre datasets propios

Ejecución efectiva30/09/2026. Mantener topología app/worker/SQLite y separación de modos. ASSETS enumera cuatro activos sintéticos; aprobar uno no cubre los otros. Se añaden operaciones asset_discovery y certificate_evidence al catálogo pasivo, con tipos/pruebas; LAB_VERIFY conserva fixture_lab aislado.

La huella de configuración incorpora catálogo/version2 y activo exacto. Aprobaciones de versiones anteriores se conservan históricamente pero ya no sirven para nuevos despachos; hay que volver a consentir. Migraciónv4 solo añade escenario de fixture a jobs, no inventa ni modifica aprobaciones.

Algoritmos consumen Dataset validado; no reciben etiquetas esperadas. AssetAdapter exige corroboración de dos fuentes distintas y preserva conflictos. CTAdapter evalúa observaciones/fechas exactas, no prueba TLS actual. Result distingue FOUND, NO_SIGNAL y UNKNOWN; evidencia conserva fechas de observaciones separadas de fecha de exportación/ingesta. Datos de demostración no acreditan asociación real.

El pipeline descarta campos extra crudos, valida Result y rechaza ampliar matched_assets fuera del activo autorizado. Huella de dataset forma parte de la evidencia/HMAC. Interface solicita aprobación nueva al cambiar activo, capacidad, modo o escenario. No hay fuentes externas, IA ni modificación de controles de egreso.
