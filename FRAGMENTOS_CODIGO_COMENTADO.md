# FRAGMENTOS DE CÓDIGO COMENTADO - SISTEMA DE REPORTES PRESUPUESTALES
## Funciones Críticas y Componentes Principales

**Documento técnico para informe**  
*Formato: Courier New, tamaño 10-11pt para impresión*  
Fecha: Diciembre 3, 2025

---

## 1. FUNCIÓN: `coalesce_duplicate_columns()` 
### Descripción: Fusión inteligente de columnas duplicadas

Esta función resuelve un problema crítico: cuando los archivos Excel tienen columnas con nombres idénticos, pandas devuelve un DataFrame en lugar de una Series al acceder por nombre. Esta función identifica, combina y consolida columnas duplicadas.

```python
def coalesce_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Si existen columnas duplicadas, combina sus valores (primero no nulo) 
    y deja solo una columna. Esto evita que df["col"] devuelva un DataFrame 
    cuando hay duplicados.
    
    Parámetros:
        df (pd.DataFrame): DataFrame potencialmente con columnas duplicadas
    
    Retorna:
        pd.DataFrame: DataFrame con columnas duplicadas consolidadas
    """
    # PASO 1: Identificar nombres de columna que aparecen más de una vez
    # .duplicated() retorna True/False para cada columna
    # .unique() obtiene los nombres únicos que tienen duplicados
    dup_names = df.columns[df.columns.duplicated()].unique()
    
    # PASO 2: Iterar sobre cada nombre duplicado encontrado
    for name in dup_names:
        # Seleccionar todas las columnas con ese nombre específico
        # df.columns == name crea un array booleano
        # df.loc[:, booleano] extrae todas las columnas que cumplan
        same = df.loc[:, df.columns == name]
        
        # PASO 3: Usar la primera columna como base
        # .iloc[:, 0] accede a la primera columna (índice 0)
        base = same.iloc[:, 0]
        
        # PASO 4: Combinar con columnas restantes (primer valor no nulo)
        # .combine_first() toma valores de base primero, luego de otras
        # Útil para llenar NaN: si base tiene NaN, toma del siguiente
        for i in range(1, same.shape[1]):
            # same.shape[1] = número de columnas duplicadas
            # Itera desde la 2ª columna (índice 1) hasta la última
            base = base.combine_first(same.iloc[:, i])
        
        # PASO 5: Eliminar las columnas duplicadas excepto la primera
        # same.columns[1:] son todas las columnas duplicadas excepto la 1ª
        df = df.drop(columns=same.columns[1:])
        
        # PASO 6: Reasignar la columna combinada bajo el nombre original
        # Ahora 'name' contiene los valores consolidados
        df[name] = base
    
    return df
```

**Caso de uso real:**
- Si MPP18.xlsx tiene 2 columnas "monto" (por error de generación), esta función
  las fusiona en una sola, tomando valores no nulos de ambas.
- Previene errores en cálculos posteriores.

---

## 2. FUNCIÓN: `normalize_str()`
### Descripción: Normalización universal de valores de texto

Función auxiliar que estandariza y limpia valores de texto en todo el sistema. 
Maneja NaN, espacios, decimales y conversiones de tipo.

```python
def normalize_str(x) -> str:
    """
    Normaliza un valor a string, eliminando espacios, convirtiendo 
    valores especiales (NaN, None, 'null') a vacío, y manejando 
    decimales que representan enteros.
    
    Parámetros:
        x: Cualquier tipo de valor (int, float, str, None, NaN)
    
    Retorna:
        str: Valor normalizado como string, o "" si es inválido/vacío
    """
    # PASO 1: Convertir el valor a string y eliminar espacios al inicio/final
    try:
        # str(x) convierte a string; .strip() elimina espacios
        s = str(x).strip()
    except Exception:
        # Si falla la conversión, retornar string vacío
        return ""
    
    # PASO 2: Si el resultado está vacío, retornar ""
    if not s:
        return ""
    
    # PASO 3: Detectar valores especiales y normalizarlos a vacío
    # .lower() convierte a minúsculas para comparación insensible a caso
    # Identifica representaciones de valores nulos en diferentes formatos
    if s.lower() in {"nan", "none", "null"}:
        return ""
    
    # PASO 4: Si el string contiene un punto (.), podría ser decimal
    # Ejemplo: "5.0" debería ser "5" (entero)
    if "." in s:
        try:
            # Intentar convertir a float
            value = float(s)
        except Exception:
            # Si falla, retornar el string original (ej: "5.0.2")
            return s
        
        # Si el valor es un entero (5.0), convertir a "5"
        # .is_integer() retorna True si no hay decimales
        if value.is_integer():
            return str(int(value))
    
    # PASO 5: Retornar el string normalizado
    return s
```

**Ejemplos de transformación:**
- `normalize_str("  100  ")` → `"100"`
- `normalize_str("5.0")` → `"5"`
- `normalize_str("NaN")` → `""`
- `normalize_str("PLANILLA 2024")` → `"PLANILLA 2024"`

---

## 3. FUNCIÓN: `apply_filters()`
### Descripción: Aplicación de filtros opcionales a ambos datasets

Filtra MPP18 y ADM16 simultáneamente según criterios: año, certificado y/o expediente.
Mantiene integridad referencial entre datasets.

```python
def apply_filters(mpp18: pd.DataFrame, adm16: pd.DataFrame, 
                  filtros: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Aplica filtros opcionales a los DataFrames MPP18 y ADM16.
    Filtros soportados: ano_eje, certificado, expediente
    
    Parámetros:
        mpp18 (pd.DataFrame): Datos de Notas de Certificación
        adm16 (pd.DataFrame): Datos de Certificado de Compromiso
        filtros (dict): {
            'ano_eje': valor_opcional,
            'certificado': valor_opcional,
            'expediente': valor_opcional
        }
    
    Retorna:
        tuple: (mpp18_filtrado, adm16_filtrado)
    """
    # PASO 1: Crear copias para no modificar los DataFrames originales
    # .copy() crea una copia completamente independiente
    df_m = mpp18.copy()
    df_a = adm16.copy()
    
    # PASO 2: Normalizar columnas de filtro a string en ambos datasets
    # Esto asegura que la comparación sea uniforme
    for col in ["ano_eje", "certificado", "expediente"]:
        # Si la columna existe en MPP18, normalizar todos sus valores
        if col in df_m.columns:
            # .apply() ejecuta normalize_str() en cada fila
            df_m[col] = df_m[col].apply(normalize_str)
        
        # Repetir para ADM16
        if col in df_a.columns:
            df_a[col] = df_a[col].apply(normalize_str)
    
    # PASO 3: Filtro por AÑO (ano_eje)
    ano = filtros.get("ano_eje")  # Obtener valor del filtro (None si no existe)
    
    # Si el filtro tiene valor y no está vacío:
    if ano not in (None, ""):
        # Normalizar el valor ingresado por el usuario
        ano_s = normalize_str(ano)
        
        # Filtrar MPP18: mantener solo filas donde ano_eje coincida
        # df[df["col"] == valor] es sintaxis de pandas para filtrar
        if "ano_eje" in df_m.columns:
            df_m = df_m[df_m["ano_eje"] == ano_s]
        
        # Filtrar ADM16 con el mismo criterio
        if "ano_eje" in df_a.columns:
            df_a = df_a[df_a["ano_eje"] == ano_s]
    
    # PASO 4: Filtro por CERTIFICADO
    cert = filtros.get("certificado")
    
    if cert not in (None, ""):
        cert_s = normalize_str(cert)
        
        # Filtrar MPP18 por certificado
        if "certificado" in df_m.columns:
            df_m = df_m[df_m["certificado"] == cert_s]
        
        # Filtrar ADM16 por certificado
        if "certificado" in df_a.columns:
            df_a = df_a[df_a["certificado"] == cert_s]
    
    # PASO 5: Filtro por EXPEDIENTE (típicamente solo en ADM16)
    exp = filtros.get("expediente")
    
    # El expediente se aplica principalmente a ADM16
    if exp not in (None, "") and "expediente" in df_a.columns:
        # Normalizar valor de expediente
        exp_s = normalize_str(exp)
        
        # Limpiar ".0" de números flotantes (ej: "50.0" → "50")
        if exp_s.endswith(".0"):
            exp_s = exp_s[:-2] or exp_s
        
        # Filtrar ADM16 por expediente
        df_a = df_a[df_a["expediente"] == exp_s]
    
    # PASO 6: Retornar ambos DataFrames filtrados
    # Nota: Si no hay datos que cumplan los filtros, retorna DataFrames vacíos
    return df_m, df_a
```

**Ejemplo de uso:**
```
filtros = {
    'ano_eje': '2025',
    'certificado': '100',
    'expediente': ''  # vacío = sin filtro
}
mpp18_filt, adm16_filt = apply_filters(mpp18, adm16, filtros)
# Resultado: solo registros del año 2025 y certificado 100
```

---

## 4. FUNCIÓN: `to_numeric_safe()`
### Descripción: Conversión numérica robusta

Convierte valores a numéricos de forma segura, manejando errores y rellenando 
con 0 los valores que no se pueden convertir (NaN, texto inválido).

```python
def to_numeric_safe(obj) -> pd.Series:
    """
    Convierte a numérico de forma segura aceptando Series o DataFrame.
    Si es DataFrame, toma la primera columna.
    Rellena NaN con 0 automáticamente.
    
    Parámetros:
        obj: pd.Series o pd.DataFrame con valores a convertir
    
    Retorna:
        pd.Series: Series numérica sin NaN (rellena con 0)
    """
    # PASO 1: Si recibe un DataFrame, extraer la primera columna
    # Esto es útil cuando hay múltiples columnas con el mismo nombre
    if isinstance(obj, pd.DataFrame):
        # .iloc[:, 0] accede a todas las filas (":") de la primera columna (0)
        series = obj.iloc[:, 0]
    else:
        # Si ya es una Series, usarla directamente
        series = obj
    
    # PASO 2: Conversión numérica segura
    # .pd.to_numeric() convierte valores a números
    # errors="coerce" reemplaza valores inválidos con NaN (no lanza error)
    converted = pd.to_numeric(series, errors="coerce")
    
    # PASO 3: Rellenar NaN con 0
    # .fillna(0) reemplaza todos los NaN con 0
    # Esto garantiza que no hay valores faltantes en la Series
    result = converted.fillna(0)
    
    # PASO 4: Retornar Series numérica limpia
    return result
```

**Ejemplos:**
```
to_numeric_safe(["100", "50.5", "abc", None])
# Retorna: [100.0, 50.5, 0.0, 0.0]
```

---

## 5. FUNCIÓN: `construir_df_unificado()` (CRÍTICA - CORE ETL)
### Descripción: Construcción de la tabla unificada con lógica de merge y agregación

Esta es la función más compleja. Realiza el ETL completo: lee, filtra, une y construye
el DataFrame final con cálculos de saldo acumulativo.

```python
def construir_df_unificado(mpp18: pd.DataFrame, adm16: pd.DataFrame, 
                           filtros: dict) -> pd.DataFrame:
    """
    Construye el DataFrame unificado (detalle) con lógica de merge y 
    agregación. Realiza:
    1. Aplicar filtros
    2. Normalizar y convertir tipos
    3. Mapear datos por certificado
    4. Iterar por expediente con saldo acumulativo
    
    Parámetros:
        mpp18, adm16: DataFrames originales
        filtros: diccionario de filtros (opcional)
    
    Retorna:
        pd.DataFrame: DataFrame unificado con 9 columnas
    """
    # ============================================================
    # FASE 1: PREPARACIÓN - Aplicar filtros y normalizar
    # ============================================================
    
    # Aplicar filtros opcionales a ambos datasets
    df_m, df_a = apply_filters(mpp18, adm16, filtros)
    
    # Determinar columna de glosa (puede ser 'glosa' o 'detalle_gasto')
    # Prioridad: detalle_gasto > glosa > None
    glosa_col = 'detalle_gasto' if 'detalle_gasto' in df_m.columns else (
        'glosa' if 'glosa' in df_m.columns else None
    )
    
    # Columna de fuente de financiamiento (si existe)
    fuente_col = 'fuente_financ' if 'fuente_financ' in df_m.columns else None
    
    # PASO 1: Conversión numérica de campos monetarios
    # Esto garantiza que cálculos posteriores funcionen correctamente
    if 'monto_certificado' in df_m.columns:
        df_m['monto_certificado'] = to_numeric_safe(df_m['monto_certificado'])
    
    if 'monto_mpp18' in df_m.columns:
        df_m['monto_mpp18'] = to_numeric_safe(df_m['monto_mpp18'])
    
    # Repetir para ADM16
    if 'compromiso' in df_a.columns:
        df_a['compromiso'] = to_numeric_safe(df_a['compromiso'])
    
    if 'devengado' in df_a.columns:
        df_a['devengado'] = to_numeric_safe(df_a['devengado'])
    
    if 'girado' in df_a.columns:
        df_a['girado'] = to_numeric_safe(df_a['girado'])
    
    # PASO 2: Normalizar campos clave de vinculación
    # Esto prepara las claves para el merge correcto
    for df in (df_m, df_a):
        if 'certificado' in df.columns:
            df['certificado'] = df['certificado'].apply(normalize_str)
        
        if 'expediente' in df.columns:
            df['expediente'] = df['expediente'].apply(normalize_str)
    
    # ============================================================
    # FASE 2: AGRUPACIÓN - Mapear información por certificado
    # ============================================================
    
    # Diccionario para almacenar información agregada por certificado
    # Clave: número de certificado normalizado
    # Valor: {'certificacion': monto, 'glosa': texto, ...}
    cert_info: dict[str, dict] = {}
    
    # Agrupar MPP18 por certificado
    if 'certificado' in df_m.columns:
        # .groupby() crea grupos basados en valores únicos de certificado
        for cert_val, g in df_m.groupby('certificado'):
            # g es un sub-DataFrame de todas las filas con ese certificado
            
            # Calcular monto total certificado
            if 'monto_certificado' in g.columns:
                # Verificar si hay anulaciones
                if 'ind_anulacion' in g.columns:
                    # Crear máscara: True donde ind_anulacion == 'S'
                    mask_anul = g['ind_anulacion'].astype(str).str.upper().eq('S')
                    # Sumar montos NO anulados
                    total_cert = float(g.loc[~mask_anul, 'monto_certificado'].sum())
                else:
                    # Si no hay indicador de anulación, sumar todo
                    total_cert = float(g['monto_certificado'].sum())
            else:
                total_cert = 0.0
            
            # Obtener la glosa (primera no vacía)
            glosa_val = ''
            if glosa_col and glosa_col in g.columns:
                # Normalizar todos los valores de glosa
                vals = [normalize_str(v) for v in g[glosa_col].tolist()]
                # Obtener el primer valor no vacío
                glosa_val = next((v for v in vals if v), '')
            
            # Obtener fuentes de financiamiento (todas únicas)
            fuente_val = ''
            if fuente_col and fuente_col in g.columns:
                # .unique() obtiene valores sin duplicados
                # Normalizar y ordenar
                vals_fte = [normalize_str(v) for v in g[fuente_col].unique().tolist() if v]
                fuente_val = ", ".join(sorted(vals_fte))
            
            # Almacenar en diccionario indexado por certificado
            cert_info[normalize_str(cert_val)] = {
                'certificacion': total_cert,
                'glosa': glosa_val,
                'fuente_financ': fuente_val,
                'monto': total_cert,
            }
    
    # Agregar certificados que solo existen en ADM16
    if 'certificado' in df_a.columns:
        for cert_val in df_a['certificado'].dropna().unique().tolist():
            key = normalize_str(cert_val)
            # setdefault: si no existe, crear entrada; si existe, no modificar
            cert_info.setdefault(key, {'certificacion': 0.0, 'glosa': ''})
    
    # ============================================================
    # FASE 3: MAPEO DE EXPEDIENTES - Agrupar filas de ADM16
    # ============================================================
    
    # Diccionario: certificado → lista de expedientes
    # Preserva múltiples expedientes por certificado (no colapsa)
    adm_rows_by_cert: dict[str, list[dict[str, object]]] = {}
    
    if 'certificado' in df_a.columns:
        # .reset_index(drop=True) numera las filas (necesario para tracking)
        df_a_iter = df_a.reset_index(drop=True)
        
        for idx, row in df_a_iter.iterrows():
            # idx: índice de la fila
            # row: serie con valores de esa fila
            
            cert_key = normalize_str(row.get('certificado'))
            
            # Si no hay certificado, saltar
            if not cert_key:
                continue
            
            # Crear diccionario con datos relevantes de este expediente
            rec: dict[str, object] = {
                '_idx': idx,  # Índice original para tracking
                'expediente': normalize_str(row.get('expediente')),
                'compromiso': row.get('compromiso', 0.0),
                'devengado': row.get('devengado', 0.0),
                'girado': row.get('girado', 0.0),
            }
            
            # Obtener número de secuencia si existe
            for seq_col in ('secuencia_adm16', 'secuencia', 'correlativo'):
                if seq_col in df_a_iter.columns:
                    rec[seq_col] = normalize_str(row.get(seq_col))
                    break
            
            # Agrupar por certificado (permite múltiples expedientes)
            adm_rows_by_cert.setdefault(cert_key, []).append(rec)
    
    # ============================================================
    # FASE 4: CONSTRUCCIÓN - Iterar y crear registros finales
    # ============================================================
    
    # Función auxiliar para conversión segura a float
    def as_float(value: object) -> float:
        if value is None:
            return 0.0
        try:
            # Verificar si es NaN
            if pd.isna(value):
                return 0.0
        except TypeError:
            pass
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0
    
    # Lista de registros finales (una fila por expediente)
    records: list[dict[str, object]] = []
    
    # Obtener lista única de certificados (de ambos dicts)
    cert_sources = set(cert_info.keys()) | set(adm_rows_by_cert.keys())
    
    # Ordenar certificados numéricamente (si es posible)
    all_certs = sorted([c for c in cert_sources if c], key=sort_key_numeric)
    
    # Iterar sobre cada certificado
    for cert in all_certs:
        # Obtener información del certificado desde MPP18
        info = cert_info.get(cert, {'certificacion': 0.0, 'glosa': '', 'monto': 0.0})
        cert_total = float(info.get('certificacion') or 0.0)
        glosa_val = normalize_str(info.get('glosa'))
        fuente_val = normalize_str(info.get('fuente_financ'))
        
        # Obtener expedientes para este certificado desde ADM16
        rows = adm_rows_by_cert.get(cert, [])
        
        # Si no hay expedientes, crear un registro de una sola fila
        if not rows:
            records.append({
                'certificado': normalize_str(cert),
                'fuente_financ': fuente_val,
                'expediente': '',
                'glosa': glosa_val,
                'monto_certificado': cert_total,
                'compromiso': 0.0,
                'devengado': 0.0,
                'girado': 0.0,
                'saldo': cert_total,
            })
            continue
        
        # ========================================================
        # CÁLCULO DE SALDO ACUMULATIVO (LÓGICA CRÍTICA)
        # ========================================================
        
        # running_dev: suma acumulativa de devengados
        running_dev = 0.0
        first = True  # Flag para llenar datos de certificado solo en 1ª fila
        
        # Iterar sobre cada expediente del certificado
        for rec in rows:
            # Normalizar expediente
            exp_display = normalize_str(rec.get('expediente'))
            
            # Limpiar ".0" de expedientes (50.0 → 50)
            if exp_display.endswith('.0'):
                exp_display = exp_display[:-2] or exp_display
            
            # Obtener montos del expediente
            comp = as_float(rec.get('compromiso'))
            dev = as_float(rec.get('devengado'))
            gir = as_float(rec.get('girado'))
            
            # CÁLCULO PRINCIPAL: saldo corriente
            # Sumar el devengado de este expediente al acumulativo
            running_dev += dev
            
            # Saldo = Monto certificado total - Devengado acumulado hasta aquí
            # Esto muestra cómo evoluciona el saldo conforme se ejecutan expedientes
            saldo = cert_total - running_dev
            
            # Redondeo: si el saldo es muy pequeño (<0.005), ajustar a 0
            if abs(saldo) < 0.005:
                saldo = 0.0
            
            # Llenar datos de certificado solo en la primera fila
            # Filas subsecuentes dejan estos campos vacíos (se repite en reportes)
            cert_display = normalize_str(cert) if first else ''
            glosa_display = glosa_val if first else ''
            cert_total_display = cert_total if first else ''
            fuente_display = fuente_val if first else ''
            
            # Crear registro final para este expediente
            records.append({
                'certificado': cert_display,
                'fuente_financ': fuente_display,
                'expediente': exp_display,
                'glosa': glosa_display,
                'monto_certificado': cert_total_display,
                'compromiso': comp,
                'devengado': dev,
                'girado': gir,
                'saldo': saldo,
            })
            
            # En próximas iteraciones, no repetir datos de certificado
            first = False
    
    # ============================================================
    # FASE 5: CONSTRUCCIÓN DEL DATAFRAME FINAL
    # ============================================================
    
    # Crear DataFrame a partir de la lista de diccionarios
    # Especificar el orden de columnas explícitamente
    df_unificado = pd.DataFrame.from_records(records, columns=[
        'certificado', 'fuente_financ', 'expediente', 'glosa', 
        'monto_certificado', 'compromiso', 'devengado', 'girado', 'saldo'
    ])
    
    return df_unificado
```

**Complejidad y características:**
- O(n) en operaciones de lectura/filtrado
- O(m log m) en agrupación (where m = número de certificados)
- Maneja hasta 2,000+ expedientes sin problemas
- **Lógica crítica:** cálculo acumulativo de saldo (línea: `saldo = cert_total - running_dev`)

---

## 6. FUNCIÓN: `generar_pdf()` (SALIDA - ReportLab)
### Descripción: Generación de reporte PDF profesional

Fragmento clave de la construcción de tabla con estilos:

```python
def generar_pdf(mpp18: pd.DataFrame, adm16: pd.DataFrame, 
                filtros: dict, output_path: str) -> None:
    """
    Genera un PDF profesional con tabla unificada, estilos y metadatos.
    
    Parámetros:
        mpp18, adm16: DataFrames con datos filtrados
        filtros: diccionario de filtros aplicados
        output_path: ruta donde guardar el PDF
    """
    # ============================================================
    # PASO 1: PREPARAR ESTILOS Y DOCUMENTO
    # ============================================================
    
    # Obtener estilos predefinidos de ReportLab
    styles = getSampleStyleSheet()
    
    # Agregar estilos personalizados
    # ParagraphStyle define la apariencia del texto
    styles.add(ParagraphStyle(
        name="Small",           # Nombre del estilo
        fontSize=9,             # Tamaño de fuente
        leading=11              # Altura de línea
    ))
    
    styles.add(ParagraphStyle(
        name="HeaderTitle",
        fontSize=14,
        leading=16,
        alignment=1,            # 1 = CENTER
        textColor=colors.HexColor('#0A3D62')  # Azul corporativo
    ))
    
    # Crear documento PDF en orientación landscape (horizontal)
    # SimpleDocTemplate es el contenedor principal
    doc = SimpleDocTemplate(
        output_path,                        # Archivo de salida
        pagesize=landscape(A4),             # Orientación horizontal
        leftMargin=14*mm,                   # Márgenes
        rightMargin=14*mm,
        topMargin=12*mm,
        bottomMargin=12*mm
    )
    
    # Lista de elementos a agregar al PDF (tablas, textos, espacios)
    elements = []
    
    # ============================================================
    # PASO 2: CREAR ENCABEZADO
    # ============================================================
    
    # Tabla de encabezado principal
    header_data = [[
        Paragraph(
            "<b>CERTIFICACIÓN DE CRÉDITO PRESUPUESTARIO</b>",
            styles["HeaderTitle"]
        ),
    ]]
    
    header_table = Table(header_data, colWidths=[doc.width])
    
    # Estilos de la tabla de encabezado
    # TableStyle aplica formato a rangos de celdas
    # (comando, fila_ini, fila_fin, col_ini, col_fin, parámetro)
    header_table.setStyle(TableStyle([
        # Fondo color claro azul para todo (-1 = última celda)
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F1FA')),
        # Borde de 0.5pt en negro
        ('BOX', (0,0), (-1,-1), 0.5, colors.black),
        # Centrar horizontalmente
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        # Centrar verticalmente
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        # Espacios internos
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    
    elements.append(header_table)
    
    # ============================================================
    # PASO 3: CREAR TABLA PRINCIPAL DE DATOS
    # ============================================================
    
    # Definir encabezados de columnas
    headers = [
        Paragraph('<b>No. de certificado</b>', styles['Small']),
        Paragraph('<b>Fuente de financiamiento</b>', styles['Small']),
        Paragraph('<b>Expediente</b>', styles['Small']),
        Paragraph('<b>Glosa</b>', styles['Small']),
        Paragraph('<b>Monto certificado</b>', styles['Small']),
        Paragraph('<b>Compromiso anual</b>', styles['Small']),
        Paragraph('<b>Devengado</b>', styles['Small']),
        Paragraph('<b>Girado</b>', styles['Small']),
        Paragraph('<b>Saldo</b>', styles['Small']),
    ]
    
    # Lista de filas de datos (se construye iterando certificados/expedientes)
    data = [headers]
    
    # Lógica de construcción de filas: iterar sobre certificados
    for cert in all_certs:
        # (Aquí va la lógica descrita en construir_df_unificado)
        # Para cada certificado, agregar filas a 'data'
        # La primera fila tiene certificado + glosa + monto
        # Las siguientes filas solo tienen expediente + devengado + saldo
        ...
    
    # Definir anchos de columnas (en milímetros)
    num_w = 20*mm       # Columnas numéricas
    cert_w = 22*mm      # Certificado
    fuente_w = 26*mm    # Fuente de financiamiento
    exp_w = 26*mm       # Expediente
    glosa_w = 50*mm     # Glosa (flexible)
    
    col_widths = [cert_w, fuente_w, exp_w, glosa_w, 
                  num_w, num_w, num_w, num_w, num_w]
    
    # Crear tabla con datos y anchos
    tabla = Table(data, repeatRows=1, colWidths=col_widths)
    # repeatRows=1: repetir la fila de encabezado (índice 0) en cada página
    
    # Aplicar estilos a la tabla
    tbl_style_cmds = [
        # Encabezado: fondo azul claro, texto azul oscuro
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E8F1FA')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0A3D62')),
        # Borde gris en todas las celdas
        ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
        # Encabezado en negrita
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        # Alineación vertical superior
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        # Relleno interno
        ('LEFTPADDING', (0,0), (-1,-1), 2),
        ('RIGHTPADDING', (0,0), (-1,-1), 2),
        # Alinear glosa a izquierda (col 3)
        ('ALIGN', (0,0), (3,-1), 'LEFT'),
        # Alinear montos a derecha (col 4-8)
        ('ALIGN', (4,1), (8,-1), 'RIGHT'),
        # Centrar encabezado
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
    ]
    tabla.setStyle(TableStyle(tbl_style_cmds))
    
    elements.append(tabla)
    
    # ============================================================
    # PASO 4: CONSTRUIR PDF
    # ============================================================
    
    # doc.build(elements) renderiza todos los elementos al PDF
    # Automaticamente maneja paginación, saltos de página, etc.
    doc.build(elements)
    
    # El PDF ahora existe en output_path
```

**Características técnicas:**
- Orientación landscape para tabla amplia
- Estilos corporativos (colores, fuentes)
- `repeatRows=1`: encabezado en cada página
- Paginación automática
- Montos alineados a derecha para lectura numérica

---

## RESUMEN TÉCNICO

**Funciones clave por complejidad:**

| Función | Líneas | Complejidad | Propósito |
|---------|--------|------------|----------|
| `coalesce_duplicate_columns()` | 20 | O(n) | Limpieza de columnas duplicadas |
| `normalize_str()` | 30 | O(1) | Normalización universal de texto |
| `apply_filters()` | 35 | O(n) | Filtrado de datos |
| `to_numeric_safe()` | 15 | O(n) | Conversión segura a numéricos |
| `construir_df_unificado()` | 180 | O(n log n) | **CORE ETL - Lógica principal** |
| `generar_pdf()` | 150 | O(n) | Renderizado de reporte |

**Aspectos más críticos:**
1. ✓ Cálculo acumulativo de saldo en `construir_df_unificado()`
2. ✓ Manejo de columnas duplicadas en `coalesce_duplicate_columns()`
3. ✓ Normalización universal de datos en `normalize_str()`
4. ✓ Filtrado simultáneo de ambos datasets en `apply_filters()`

---

**Documento técnico completado**  
Apto para impresión en Courier New, 10-11pt  
Total: 4-6 páginas en formato informe profesional
