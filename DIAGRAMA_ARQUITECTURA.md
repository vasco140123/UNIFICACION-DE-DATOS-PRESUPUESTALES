**Diagrama de Arquitectura del Software — Reportes Presupuestales**

Resumen: el sistema integra dos fuentes Excel (MPP18 y ADM16), una GUI basada en PySide6, un módulo ETL que unifica y transforma los datos en un DataFrame en memoria y módulos de salida que generan PDF (ReportLab) y Excel (.xlsx via openpyxl).

1) PlantUML
- Archivo con diagrama: `architecture.puml` (ubicado en la raíz del proyecto).
- Contiene un diagrama de componentes que muestra el flujo: Input Excel -> GUI -> ETL -> DataFrame Unificado -> PDF/Excel.

2) Cómo renderizar el diagrama (opciones)

- Opción local (requiere Java y `plantuml.jar`):
  1. Descarga `plantuml.jar` desde https://plantuml.com/download
  2. Abre PowerShell en la carpeta del proyecto
  3. Ejecuta:

```powershell
java -jar C:\ruta\a\plantuml.jar .\architecture.puml
```

  - Esto generará `Figura 01 - Arquitectura - Reportes Presupuestales (MPP18 y ADM16).png` (y/o `architecture.svg`) en la misma carpeta.

- Opción en línea:
  - Pega el contenido de `architecture.puml` en https://www.planttext.com/ o https://plantuml.com/online

3) Descripción de componentes (para incluir en tu informe)

- Entradas (Excel):
  - `MPP18.xlsx`: Notas de certificación (40 columnas). Origen de `glosa`, `monto` y metainformación del certificado.
  - `ADM16.xlsx`: Certificados de compromiso/ejecución (15 columnas). Origen de `expediente`, `monto_certificado`, `compromiso`, `devengado`, `girado`.

- Interfaz (GUI - PySide6):
  - `FileField` y botones en `MainWindow` permiten seleccionar archivos, definir filtros (ano_eje, certificado, expediente) y lanzar acciones: `on_generate` (PDF) y `on_export_excel` (Excel).
  - También muestra previews (primeras filas) usando `PreviewTableModel`.

- Módulo ETL:
  - `read_inputs(mpp18_path, adm16_path)`: lee los Excel y aplica renombramientos.
  - `coalesce_duplicate_columns(df)`: combina columnas duplicadas (si existen).
  - `apply_filters(mpp18, adm16, filtros)`: aplica filtros opcionales (ano_eje, certificado, expediente).
  - `construir_df_unificado(mpp18, adm16, filtros)`: crea la tabla `detalle` con filas por expediente y calcula `saldo` como `monto_certificado - running_devengado`.

- Base Unificada (DataFrame en memoria):
  - Estructura salida: columnas `certificado, expediente, glosa, monto_certificado, compromiso, devengado, girado, saldo`.
  - Usada tanto por ReportLab como por `pandas.ExcelWriter`.

- Módulos de salida:
  - `ReportLab (generar_pdf)`: recibe el DataFrame y genera un PDF estilo "Nota de Certificación" (landscape, estilos, tabla con repeatRows).
  - `pandas.ExcelWriter` (engine=openpyxl): exporta dos hojas: `Detalle` y `Totales`.

4) Texto listo para pegar en el informe (sección "Diagrama de Arquitectura")

"El sistema sigue una arquitectura modular y orientada a datos:
- Inputs: dos archivos Excel (`MPP18.xlsx` y `ADM16.xlsx`) son seleccionados por el usuario mediante la interfaz gráfica (PySide6).
- ETL: al ejecutar la acción, el Módulo ETL carga los archivos, resuelve columnas duplicadas, normaliza y convierte los datos, y aplica los filtros solicitados. Genera un DataFrame unificado en memoria que contiene el detalle por expediente y los totales por certificado.
- Outputs: el DataFrame se consume por dos rutas: (1) `ReportLab` genera un PDF con formato profesional; (2) `pandas.ExcelWriter` exporta las hojas `Detalle` y `Totales` en un `.xlsx`.
"

5) Notas y recomendaciones
- Mantén `architecture.puml` junto con el informe para regenerar el PNG si deseas actualizar el diagrama.
- Si prefieres, puedo generar el PNG directamente y añadirlo al repo; dime si quieres que lo haga (requiere ejecutar PlantUML aquí o usar un servicio online).

---

Archivos creados:
- `architecture.puml`
- `DIAGRAMA_ARQUITECTURA.md`

Ubicación: `c:\Users\PC\Desktop\PPP presupuesto\CODIGO 5.0\CODIGO 2.0\`
