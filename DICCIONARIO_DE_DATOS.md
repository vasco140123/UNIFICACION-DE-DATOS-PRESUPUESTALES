# DICCIONARIO DE DATOS - SISTEMA DE REPORTES PRESUPUESTALES
## Proyecto: Unificación y Generación de Reportes (MPP18 + ADM16)

---

## 1. INTRODUCCIÓN

Este diccionario de datos documenta todas las variables utilizadas en el Sistema de Reportes Presupuestales, el cual integra datos de dos fuentes principales:
- **MPP18**: Archivo de Notas de Certificación Presupuestaria (3,382 registros, 40 columnas)
- **ADM16**: Archivo de Certificado de Compromiso y Ejecución (2,541 registros, 15 columnas)

El sistema realiza transformaciones, unificaciones y validaciones que generan reportes en PDF y Excel.

---

## 2. VARIABLES DE ENTRADA - MPP18 (NOTAS DE CERTIFICACIÓN)

| Variable | Nombre Descriptivo | Tipo Dato | Origen | Rango/Valores | Descripción | Transformación |
|----------|-------------------|-----------|--------|---------------|-------------|-----------------|
| **ano_eje** | Año de Ejercicio | INT | MPP18 | 2025 | Año fiscal en el que se ejecuta el certificado | Normalización a string; usado para filtrado por año |
| **sec_ejec** | Sección Ejecutora | INT | MPP18 | 1-200 (aprox.) | Código de la entidad ejecutora (institución pública) | Sin transformación; informativo |
| **certificado** | Número de Certificado | INT | MPP18 | 1-1,245 (1,245 valores únicos) | Identificador único del certificado de crédito presupuestario | Normalización a string; clave de agrupación primaria |
| **tipo_certificado** | Tipo de Certificado | INT | MPP18 | 1-10 (aprox.) | Clasificación del tipo de certificado (adicional, modificatoria, etc.) | Sin transformación; informativo |
| **tipo_operacion** | Tipo de Operación | FLOAT | MPP18 | Valores numéricos o vacíos | Clasificación de operación presupuestaria (gasto, inversión) | Sin transformación; informativo |
| **secuencia** | Secuencia MPP18 | INT | MPP18 | 1-N | Número secuencial de registro dentro del certificado | Sin transformación; orden interno |
| **correlativo** | Correlativo | INT | MPP18 | 1-N | Correlativo adicional de identificación | Sin transformación; informativo |
| **fuente_financ** | Fuente de Financiamiento | INT | MPP18 | 1-20 (aprox.) | Código de fuente de recursos (presupuesto, donaciones, etc.) | Sin transformación; informativo |
| **etapa** | Etapa del Proceso | INT | MPP18 | 1-5 (aprox.) | Fase en que se encuentra el registro (certificación, devengado, pagado) | Sin transformación; informativo |
| **es_compromiso** | Es Compromiso | STRING | MPP18 | S, N | Indicador si el registro constituye un compromiso | Sin transformación; clasificador |
| **ind_anulacion** | Indicador de Anulación | STRING | MPP18 | S, N | Flag que indica si el certificado fue anulado | Conversión a mayúsculas; usado para filtrar montos válidos |
| **cod_doc** | Código Documento | INT | MPP18 | 1-100 (aprox.) | Tipo de documento soporte (comprobante, factura, etc.) | Sin transformación; trazabilidad |
| **num_doc** | Número Documento | STRING | MPP18 | Formato: NNN-YYYY-XXX | Número único del documento soporte | Sin transformación; trazabilidad |
| **fecha_doc** | Fecha Documento | DATETIME | MPP18 | DD/MM/YYYY | Fecha de emisión del documento soporte | Sin transformación; temporal |
| **mes_eje** | Mes de Ejercicio | INT | MPP18 | 1-12 | Mes en que se ejecuta la transacción | Sin transformación; temporal |
| **ind_certificacion** | Indicador Certificación | STRING | MPP18 | S, N | Indica si el registro fue certificado | Sin transformación; estado |
| **tipo_registro** | Tipo Registro | STRING | MPP18 | Valores específicos | Clasificación del registro | Sin transformación; informativo |
| **fecha_bd_oracle** | Fecha en BD Oracle | DATETIME | MPP18 | DD/MM/YYYY | Timestamp de ingreso a la base de datos | Sin transformación; auditoria |
| **id_clasificador** | ID Clasificador | STRING | MPP18 | Codes alfanuméricos | Identificador de clasificador presupuestario | Sin transformación; clasificación |
| **sec_func** | Sección Funcional | INT | MPP18 | 1-100 (aprox.) | Código de clasificación funcional | Sin transformación; clasificación |
| **estado_registro** | Estado del Registro | STRING | MPP18 | A, I, M, etc. | Estado actual del registro (Activo, Inactivo, Modificado) | Sin transformación; estado |
| **estado_envio** | Estado de Envío | STRING | MPP18 | T, P, etc. | Estado de envío a sistema externo | Sin transformación; estado |
| **estado_reg_nombre** | Nombre del Estado | STRING | MPP18 | "APROBADO", "PENDIENTE", etc. | Descripción legible del estado | Sin transformación; display |
| **categ_gasto** | Categoría Gasto | INT | MPP18 | 1-10 (aprox.) | Clasificación de categoría de gasto | Sin transformación; clasificación |
| **tipo_transaccion** | Tipo de Transacción | INT | MPP18 | 1-5 (aprox.) | Tipo de transacción presupuestaria | Sin transformación; clasificación |
| **generica** | Clasificación Genérica | INT | MPP18 | 1-100 (aprox.) | Código de clasificación genérica de gasto | Sin transformación; clasificación |
| **subgenerica** | Clasificación Subgenérica | INT | MPP18 | 1-500 (aprox.) | Código de clasificación subgenérica | Sin transformación; clasificación |
| **subgenerica_det** | Subgenérica Detalle | INT | MPP18 | 1-1000 (aprox.) | Clasificación subgenérica con detalle | Sin transformación; clasificación |
| **especifica** | Clasificación Específica | INT | MPP18 | 1-1000 (aprox.) | Clasificación específica de gasto | Sin transformación; clasificación |
| **especifica_det** | Específica Detalle | INT | MPP18 | 1-5000 (aprox.) | Clasificación específica con máximo detalle | Sin transformación; clasificación |
| **programa** | Programa Presupuestario | INT | MPP18 | 1-500 (aprox.) | Código de programa | Sin transformación; clasificación |
| **prod_pry** | Producto/Proyecto | INT | MPP18 | 1-5000 (aprox.) | Código de producto o proyecto | Sin transformación; clasificación |
| **act_ai_obra** | Actividad/Acción/Obra | INT | MPP18 | 1-5000 (aprox.) | Código de actividad, acción institucional u obra | Sin transformación; clasificación |
| **funcion** | Función | INT | MPP18 | 1-50 (aprox.) | Código de función | Sin transformación; clasificación |
| **division_func** | División Funcional | INT | MPP18 | 1-200 (aprox.) | Código de división funcional | Sin transformación; clasificación |
| **grupo_func** | Grupo Funcional | INT | MPP18 | 1-500 (aprox.) | Código de grupo funcional | Sin transformación; clasificación |
| **meta** | Meta de Gasto | INT | MPP18 | 1-5000 (aprox.) | Código de meta presupuestaria | Sin transformación; clasificación |
| **finalidad** | Finalidad | INT | MPP18 | 1-50 (aprox.) | Código de finalidad | Sin transformación; clasificación |
| **monto** | Monto Original | FLOAT | MPP18 | 0.00 - 5,000,000.00 (2,080 valores únicos) | Monto total del certificado en soles | Conversión numérica segura; reemplazo de NaN con 0 |
| **glosa** | Glosa/Descripción | STRING | MPP18 | Texto descriptivo (1,242 valores únicos) | Descripción detallada del objeto del gasto (hasta 200 caracteres) | Normalización de espacios; preservación en reportes |

---

## 3. VARIABLES DE ENTRADA - ADM16 (CERTIFICADO DE COMPROMISO Y EJECUCIÓN)

| Variable | Nombre Descriptivo | Tipo Dato | Origen | Rango/Valores | Descripción | Transformación |
|----------|-------------------|-----------|--------|---------------|-------------|-----------------|
| **ano_eje** | Año de Ejercicio | INT | ADM16 | 2025 | Año fiscal | Normalización a string; filtrado por año |
| **sec_ejec** | Sección Ejecutora | INT | ADM16 | 1-200 (aprox.) | Código de entidad ejecutora | Sin transformación; vinculación con MPP18 |
| **certificado** | Número de Certificado | INT | ADM16 | 1-1,271 (1,271 valores únicos) | Identificador del certificado | Normalización a string; clave de vinculación con MPP18 |
| **certificacion** | Indicador Certificación | INT | ADM16 | 0, 1 | Flag numérico de certificación | Sin transformación; estado |
| **secuencia** | Secuencia ADM16 | INT | ADM16 | 1-N | Número secuencial dentro de certificado | Sin transformación; orden |
| **ciclo** | Ciclo | STRING | ADM16 | G, A, etc. | Ciclo presupuestario (Generado, Anulado) | Sin transformación; estado |
| **fase** | Fase | STRING | ADM16 | C, P, etc. | Fase de ejecución (Certificación, Pagado) | Sin transformación; estado |
| **moneda** | Moneda | STRING | ADM16 | "S/.", "USD", etc. | Código de moneda | Sin transformación; información |
| **expediente** | Número de Expediente | FLOAT | ADM16 | 1.0 - 99,999.0 (2,450 valores únicos) | Identificador único del expediente/orden | Conversión segura a string; normalización de decimales; clave de detalle |
| **fecha_certi** | Fecha de Certificación | STRING | ADM16 | DD/MM/YYYY | Fecha en que se certificó | Conversión a datetime; temporal |
| **monto_certificado** | Monto Certificado | FLOAT | ADM16 | 0.00 - 5,000,000.00 | Total moneda certificada | Conversión numérica segura; reemplazo NaN con 0 |
| **monto_comp_anual** | Monto Compromiso Anual | FLOAT | ADM16 | 0.00 - 5,000,000.00 (944 valores únicos) | Monto total de compromiso presupuestario anual | Conversión numérica segura; suma por expediente |
| **compromiso** | Compromiso Anual | FLOAT | ADM16 | 0.00 - 5,000,000.00 | Compromiso generado en el año | Conversión numérica; renombrado de monto_comp_anual |
| **devengado** | Monto Devengado | FLOAT | ADM16 | 0.00 - 5,000,000.00 | Monto recibido/acreditado en la ejecución | Conversión numérica segura; sum por expediente; base del saldo |
| **girado** | Monto Girado | FLOAT | ADM16 | 0.00 - 5,000,000.00 | Monto pagado/girado | Conversión numérica; información |

---

## 4. VARIABLES DE SALIDA - UNIFICADAS Y TRANSFORMADAS

### 4.1 DATAFRAME UNIFICADO (Detalle completo)

| Variable | Nombre Descriptivo | Tipo Dato | Origen | Cálculo/Transformación | Descripción | Uso |
|----------|-------------------|-----------|--------|----------------------|-------------|-----|
| **certificado** | Número de Certificado | STRING | MPP18 + ADM16 | Normalización con ffill() en filas vacías | Identificador del certificado (repetido para múltiples expedientes) | Agrupación, filtrado, reporte |
| **expediente** | Número de Expediente | STRING | ADM16 | Conversión float→string; eliminación de ".0" | Identificador del expediente (orden de compra/pago) | Detalle por expediente |
| **glosa** | Descripción del Gasto | STRING | MPP18 | Normalización; primera glosa no vacía por certificado | Descripción detallada del objeto de gasto | Display, reporte |
| **monto_certificado** | Monto Certificado Total | FLOAT | MPP18 | MAX() por certificado; conversión numérica; excluyendo anulados | Monto total certificado (excluyendo anulaciones) | Cálculo base |
| **compromiso** | Compromiso Anual | FLOAT | ADM16 | Conversión numérica; renombrado de monto_comp_anual | Compromiso presupuestario anual del expediente | Detalle de ejecución |
| **devengado** | Monto Devengado | FLOAT | ADM16 | Conversión numérica; SUM() acumulativo por certificado | Monto devengado (acreditado) por expediente | Cálculo de saldo |
| **girado** | Monto Girado | FLOAT | ADM16 | Conversión numérica; preservación de valor | Monto pagado del expediente | Información complementaria |
| **saldo** | Saldo (Certificado - Devengado) | FLOAT | Cálculo | certificado_monto - SUM(devengado) | Diferencia entre certificado total y devengado acumulado | Indicador de ejecución pendiente |

### 4.2 DATAFRAME TOTALES (Agregado por Certificado)

| Variable | Nombre Descriptivo | Tipo Dato | Origen | Agregación | Descripción | Uso |
|----------|-------------------|-----------|--------|-----------|-------------|-----|
| **certificado** | Número de Certificado | STRING | Unificado | Agrupador | Certificado único | Agrupación |
| **glosa** | Descripción | STRING | Unificado | FIRST() | Primera glosa del certificado | Display |
| **monto_certificado** | Monto Total Certificado | FLOAT | Unificado | MAX() | Total certificado para ese número | Base de cálculo |
| **devengado** | Devengado Total | FLOAT | Unificado | SUM() | Suma total de todos los devengados del certificado | Comparativa |
| **saldo** | Saldo Total | FLOAT | Calculado | MAX - SUM | Diferencia total por certificado | KPI principal |

---

## 5. FILTROS APLICABLES

| Filtro | Parámetro | Tipo | Rango | Descripción | Aplicación |
|--------|-----------|------|-------|-------------|-----------|
| **Año de Ejercicio** | ano_eje | STRING | "2025" o similar | Filtra registros por año fiscal | Ambos datasets (MPP18, ADM16) |
| **Número Certificado** | certificado | STRING | "1", "2", "1245", etc. | Filtra por certificado específico | Ambos datasets; clave primaria |
| **Número Expediente** | expediente | STRING | "50", "100", "2450", etc. | Filtra por expediente específico | ADM16; detalle |

---

## 6. TRANSFORMACIONES Y VALIDACIONES CLAVE

### 6.1 Normalización de Datos
- **Textos**: Eliminación de espacios, conversión a mayúsculas, normalización de NaN a string vacío
- **Números**: Conversión segura con `.fillna(0)`, rechazo de valores no numéricos
- **Fechas**: Conversión a formato datetime; preservación de formato original en display

### 6.2 Agrupaciones y Cálculos
- **Por Certificado**: Se agrupa monto_certificado (MAX), glosa (FIRST), devengado (SUM acumulativo)
- **Por Expediente**: Se preservan múltiples expedientes por certificado (no colapso)
- **Saldo Corriente**: Se calcula de forma acumulativa: saldo(n) = certificado - SUM(devengado hasta fila n)

### 6.3 Filtrado
- Se aplican en secuencia: año → certificado → expediente
- Ambos datasets se filtran simultáneamente
- Si uno vacía, la tabla resultante refleja solo datos del otro

### 6.4 Fusión (Merge)
- **Clave**: certificado (inner-left join: se mantienen todos los MPP18, se agregan ADM16 si coinciden)
- **Resultado**: Múltiples expedientes pueden mapear a un certificado

---

## 7. ESTADÍSTICAS DE LOS DATOS

| Métrica | MPP18 | ADM16 | Unificado |
|---------|-------|-------|-----------|
| **Total de Registros** | 3,382 | 2,541 | 2,541 (según ADM16) |
| **Certificados Únicos** | 1,245 | 1,271 | ~1,245 |
| **Expedientes Únicos** | N/A | 2,450 | 2,450 |
| **Montos Únicos (certificado)** | 2,080 | 944 | ~944 |
| **Rango de Monto** | 0.00 - 5,000,000+ | 0.00 - 5,000,000+ | 0.00 - 5,000,000+ |
| **Año Fiscal** | 2025 | 2025 | 2025 |
| **Campos Clave** | 40 | 15 | 8 (unificado) |

---

## 8. CASOS DE USO Y FLUJOS

### Caso 1: Filtrado por Certificado
- Entrada: certificado = "1"
- Proceso: Se filtra MPP18 donde certificado=1, se obtiene su monto y glosa; se filtran expedientes en ADM16 donde certificado=1
- Salida: Tabla con 1+ filas (tantas como expedientes tenga el certificado 1)

### Caso 2: Filtrado por Año y Certificado
- Entrada: ano_eje = "2025", certificado = "100"
- Proceso: Ambos filtros aplicados en AND lógico
- Salida: Solo expedientes del certificado 100 del año 2025

### Caso 3: Cálculo de Saldo Corriente
- Para cada fila de expediente se calcula: saldo = monto_certificado - (SUM devengado hasta esa fila)
- Permite ver cómo evoluciona el disponible conforme se ejecutan expedientes
- Última fila = saldo final del certificado

---

## 9. NOTAS TÉCNICAS

- **Duplicados**: Las columnas certificado y glosa se repiten deliberadamente en cada fila de expediente para integridad del reporte
- **NaN Handling**: Todos los NaN en campos numéricos → 0; en campos texto → ""
- **Precisión Numérica**: 2 decimales para moneda; redondeo automático en display
- **Ordenamiento**: Certificados por valor numérico; expedientes por secuencia/correlativo; sin caracteres especiales
- **Validación**: Montos negativos NO están permitidos; se normalizan a 0
- **Vinculación**: Basada únicamente en campo "certificado" (año y sec_ejec son informativos)

---

## 10. CAMPOS ORIGINALES NO UTILIZADOS EN REPORTE

Los siguientes campos de MPP18 están disponibles pero no se muestran en reporte PDF/Excel final (se preservan en memoria para auditoría):
- Clasificadores funcionales: sec_func, funcion, division_func, grupo_func
- Clasificadores presupuestarios: generica, subgenerica, especifica, programa, meta, etc.
- Estados y tipos: tipo_certificado, tipo_operacion, etapa, es_compromiso, ind_anulacion, ind_certificacion, etc.
- Trazabilidad: cod_doc, num_doc, fecha_doc, fecha_bd_oracle, estado_registro, estado_envio, etc.

Estos campos pueden ser incluidos en reportes futuros si se requiere mayor detalle.

---

**Documento generado**: Noviembre 30, 2025
**Versión**: 1.0
**Sistema**: Reportes Presupuestales - Unificador MPP18 + ADM16
