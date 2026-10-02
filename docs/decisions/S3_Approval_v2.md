# Implementación de Approval independiente — 30/09/2026

Estado: implementada y probada para el fixture; alineación con la entidad propuesta en Semana 2 y el bloque 3 de Semana 3. No representa aprobación académica ni ampliación del alcance. Javier pidió revisar y cerrar los pendientes técnicos; se implementa el contrato previsto en vez de mantener la simplificación anterior.

Authorization conserva el permiso/vigencia. Approval conserva consentimiento explícito (persona, fecha, tipo EXECUTION, activo, modo y huella), tiene clave externa a Authorization y referencia propia. API guarda ambos en una transacción; API/worker exigen el consentimiento correspondiente. El evento APPROVED incluye ambas referencias.

Migración v2 atómica: copia consentimientos ya explícitos de v1 usando datos originales y registra la versión. No agrega eventos históricos ni fechas actuales como aprobación pasada. No repite el backfill, incluso si posteriormente se borra una aprobación. Columnas v1 redundantes se mantienen por compatibilidad de esta primera evolución. Gates de laboratorio/publicación siguen fuera del alcance del fixture.

Verificación: 18 pruebas Windows/Linux; casos específicos de ausencia de Approval y backfill idempotente; esquema del volumen existente con integrity_check ok, cero aprobaciones faltantes y cero violaciones de claves externas.
