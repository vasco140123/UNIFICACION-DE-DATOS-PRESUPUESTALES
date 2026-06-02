# Sistema de Reconciliación y Reportes Presupuestales (UNCP)

Este proyecto es una herramienta de software diseñada para automatizar la unificación, filtrado y generación de reportes a partir de información presupuestal de la **Universidad Nacional del Centro del Perú (UNCP)**. Permite conciliar la información de las certificaciones presupuestales con la ejecución real de los gastos.

## 📋 Descripción del Problema y Solución

En la administración pública, es común contar con dos fuentes de datos clave:

1. **MPP18 (Certificaciones):** Contiene los créditos presupuestarios aprobados, montos certificados, metas y glosas asociadas.
2. **ADM16 (Ejecución/Compromisos):** Registra el avance de la ejecución financiera, detallando los expedientes, compromisos anuales, devengados y montos girados.

Este sistema realiza un cruce inteligente (*outer join*) de ambas fuentes usando como clave de unión el **Año de Ejecución (`ano_eje`)** y el **Número de Certificado (`certificado`)**. Con esto, calcula automáticamente el saldo presupuestal restante:

$$
\text{Saldo} = \text{Monto Certificado} - \text{Devengado}
$$

---

## ✨ Características Principales

* **Unificación Inteligente:** Cruce automático de archivos Excel sin pérdida de registros.
* **Limpieza de Datos:** Estandarización de columnas y control de tipos para prevenir errores al exportar a Excel.
* **Filtros Avanzados:** Filtrado interactivo por año (`ano_eje`), número de certificado y número de expediente.
* **Doble Interfaz de Usuario:**
  * **Consola:** Script automatizable ([main.py](file:///d:/DOCUS/proyectos/CODIGO%205.0/CODIGO%202.0/main.py)).
  * **UI Básica:** Diseñada en Tkinter ([gui_unificador.py](file:///d:/DOCUS/proyectos/CODIGO%205.0/CODIGO%202.0/gui_unificador.py)).
  * **UI Profesional (Recomendado):** Diseñada en PySide6/Qt ([gui_reportes.py](file:///d:/DOCUS/proyectos/CODIGO%205.0/CODIGO%202.0/gui_reportes.py)), que incluye previsualización de tablas, logs en tiempo real y opciones avanzadas.
* **Exportación Multiformato:**
  * **PDF Profesional:** Diseño horizontal tipo "Nota de Certificación" con desgloses detallados y cuadros resumen de totales.
  * **Excel Formateado:** Libro con dos hojas (`Detalle` y `Totales`) autocompletadas y con formatos numéricos correctos.

---

## 📂 Estructura del Proyecto

* **`main.py`**: Lógica central de unificación por consola.
* **`gui_unificador.py`**: Interfaz simple en Tkinter para unir archivos Excel.
* **`gui_reportes.py`**: Interfaz principal en PySide6 con previsualización, filtros y generador de reportes PDF/Excel.
* **`reporte.py`**: Módulo auxiliar para la generación de PDFs verticales.
* **`ReportesPresupuestales.spec`**: Configuración de PyInstaller para compilar la aplicación a un archivo `.exe` ejecutable en Windows.
* **`requirements.txt`**: Dependencias de Python requeridas.
* **`resources/`**: Contiene recursos visuales como el ícono de la aplicación (`app.ico`).

---

## 🛠️ Requisitos e Instalación

### Requisitos Previos

* Python 3.10 o superior instalado.

### Instalación de Dependencias

Se recomienda utilizar un entorno virtual de Python:

```bash
# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual (en Windows PowerShell)
.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt
```

Las dependencias principales instaladas son:

* `pandas`
* `openpyxl`
* `reportlab`
* `PySide6`

---

## 🚀 Instrucciones de Uso

### 1. Ejecutar la interfaz principal de reportes (Recomendada)

Para abrir la interfaz gráfica avanzada con visualización previa y filtros:

```bash
python gui_reportes.py
```

### 2. Ejecutar el unificador simple

Si solo deseas cruzar los archivos MPP18 y ADM16 sin filtros avanzados ni visualización:

```bash
python gui_unificador.py
```

### 3. Ejecutar por consola

Si deseas unificar los archivos locales de manera directa:

```bash
python main.py
```

---

## 📦 Compilación a Ejecutable (.exe)

Puedes compilar la aplicación para distribuirla a usuarios que no tengan Python instalado:

```bash
# Instalar PyInstaller en el entorno
pip install pyinstaller

# Compilar usando el archivo spec
pyinstaller ReportesPresupuestales.spec --clean
```

El ejecutable resultante se encontrará dentro de la carpeta `dist/ReportesPresupuestales/`.
