# -*- coding: utf-8 -*-
"""
Interfaz gráfica para unificar datos de MPP18 y ADM16.
Permite seleccionar manualmente los dos archivos Excel de entrada y genera como salida:
- Data_Unificada.xlsx (Excel, engine=openpyxl)
- Data_Unificada.csv (CSV, UTF-8 con BOM)

La lógica de unificación replica lo implementado en main.py:
- Renombra columnas según los mapas definidos (consistencia de nombres)
- Une por claves ["ano_eje", "certificado"] con merge outer
- Convierte todas las columnas a texto antes de exportar

Requisitos:
- pandas
- openpyxl

Ejecutar:
    py gui_unificador.py
"""

import os
import sys
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox

import pandas as pd


# ==========================
# Configuración y constantes
# ==========================
APP_TITLE = "Unificación de Datos Presupuestales (MPP18 + ADM16)"
DEFAULT_OUTPUT_BASENAME = "Data_Unificada"

# Mapeos de columnas (idéntico a main.py)
MAP_MPP18 = {
    "monto": "monto_certificado",
    "glosa": "detalle_gasto",
}

MAP_ADM16 = {
    "monto_comp_anual": "compromiso",
    "monto_devengado": "devengado",
    "monto_girado": "girado",
}

# Claves de unión (idéntico a main.py)
MERGE_KEYS = ["ano_eje", "certificado"]


def unify_data(mpp18_path: str, adm16_path: str) -> pd.DataFrame:
    """Lee, renombra y unifica los datos de MPP18 y ADM16.

    - Lee ambos Excel con pandas.read_excel
    - Renombra columnas según MAP_MPP18 y MAP_ADM16
    - Une por MERGE_KEYS con how="outer"
    - Convierte todas las columnas a texto

    Retorna el DataFrame unificado.
    """
    # 1. Carga de datos
    mpp18 = pd.read_excel(mpp18_path)
    adm16 = pd.read_excel(adm16_path)

    # 2. Renombrar columnas para consistencia
    mpp18 = mpp18.rename(columns=MAP_MPP18)
    adm16 = adm16.rename(columns=MAP_ADM16)

    # 3. Unificación
    df_unificado = pd.merge(
        mpp18,
        adm16,
        on=MERGE_KEYS,
        how="outer",
        suffixes=("_mpp18", "_adm16"),
    )

    # 4. Convertir todo a texto (para evitar problemas de tipos en Excel)
    for col in df_unificado.columns:
        df_unificado[col] = df_unificado[col].astype(str)

    return df_unificado


def export_outputs(df_unificado: pd.DataFrame, output_dir: str, basename: str) -> tuple[str, str]:
    """Exporta el DataFrame unificado a XLSX y CSV.

    Devuelve (ruta_excel, ruta_csv)
    """
    os.makedirs(output_dir, exist_ok=True)

    xlsx_path = os.path.join(output_dir, f"{basename}.xlsx")
    csv_path = os.path.join(output_dir, f"{basename}.csv")

    # Excel
    df_unificado.to_excel(xlsx_path, index=False, engine="openpyxl")

    # CSV con BOM para Excel
    df_unificado.to_csv(csv_path, index=False, encoding="utf-8-sig")

    return xlsx_path, csv_path


class UnificadorApp:
    def __init__(self, master: tk.Tk) -> None:
        self.master = master
        master.title(APP_TITLE)
        master.geometry("720x320")
        try:
            master.iconbitmap(default="")
        except Exception:
            pass

        # Variables de estado
        self.var_mpp18 = tk.StringVar()
        self.var_adm16 = tk.StringVar()
        self.var_output_dir = tk.StringVar(value=os.getcwd())
        self.var_basename = tk.StringVar(value=DEFAULT_OUTPUT_BASENAME)

        # Construcción de la UI
        self._build_ui()

    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 6}

        # Fila MPP18
        frm_mpp18 = tk.Frame(self.master)
        frm_mpp18.pack(fill="x", **pad)
        tk.Label(frm_mpp18, text="Archivo MPP18 (certificaciones):").pack(side="left")
        tk.Entry(frm_mpp18, textvariable=self.var_mpp18, width=70).pack(side="left", padx=6)
        tk.Button(frm_mpp18, text="Seleccionar...", command=self.select_mpp18).pack(side="left")

        # Fila ADM16
        frm_adm16 = tk.Frame(self.master)
        frm_adm16.pack(fill="x", **pad)
        tk.Label(frm_adm16, text="Archivo ADM16 (ejecución):").pack(side="left")
        tk.Entry(frm_adm16, textvariable=self.var_adm16, width=70).pack(side="left", padx=6)
        tk.Button(frm_adm16, text="Seleccionar...", command=self.select_adm16).pack(side="left")

        # Fila carpeta salida
        frm_outdir = tk.Frame(self.master)
        frm_outdir.pack(fill="x", **pad)
        tk.Label(frm_outdir, text="Carpeta de salida:").pack(side="left")
        tk.Entry(frm_outdir, textvariable=self.var_output_dir, width=70).pack(side="left", padx=6)
        tk.Button(frm_outdir, text="Cambiar...", command=self.select_output_dir).pack(side="left")

        # Fila nombre base
        frm_base = tk.Frame(self.master)
        frm_base.pack(fill="x", **pad)
        tk.Label(frm_base, text="Nombre de archivo (sin extensión):").pack(side="left")
        tk.Entry(frm_base, textvariable=self.var_basename, width=40).pack(side="left", padx=6)

        # Botones de acción
        frm_actions = tk.Frame(self.master)
        frm_actions.pack(fill="x", **pad)
        tk.Button(frm_actions, text="Generar Unificado", command=self.on_generate, width=20).pack(side="left")
        tk.Button(frm_actions, text="Abrir carpeta de salida", command=self.open_output_dir, width=20).pack(side="left", padx=6)

        # Área de estado/mensajes
        frm_status = tk.Frame(self.master)
        frm_status.pack(fill="both", expand=True, **pad)
        tk.Label(frm_status, text="Estado:").pack(anchor="w")
        self.txt_status = tk.Text(frm_status, height=8)
        self.txt_status.pack(fill="both", expand=True)
        self._log("Listo. Seleccione los archivos MPP18 y ADM16 para comenzar.")

    def _log(self, msg: str) -> None:
        self.txt_status.insert("end", msg + "\n")
        self.txt_status.see("end")
        self.master.update_idletasks()

    def select_mpp18(self) -> None:
        path = filedialog.askopenfilename(
            title="Seleccionar archivo MPP18",
            filetypes=[
                ("Excel", "*.xlsx;*.xls"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if path:
            self.var_mpp18.set(path)
            # Ajustar carpeta de salida por defecto a la del archivo
            if not self.var_output_dir.get() or self.var_output_dir.get() == os.getcwd():
                self.var_output_dir.set(os.path.dirname(path))

    def select_adm16(self) -> None:
        path = filedialog.askopenfilename(
            title="Seleccionar archivo ADM16",
            filetypes=[
                ("Excel", "*.xlsx;*.xls"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if path:
            self.var_adm16.set(path)
            if not self.var_output_dir.get() or self.var_output_dir.get() == os.getcwd():
                self.var_output_dir.set(os.path.dirname(path))

    def select_output_dir(self) -> None:
        path = filedialog.askdirectory(title="Seleccionar carpeta de salida")
        if path:
            self.var_output_dir.set(path)

    def open_output_dir(self) -> None:
        path = self.var_output_dir.get().strip()
        if not path:
            messagebox.showinfo(APP_TITLE, "Seleccione una carpeta de salida.")
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f'open "{path}"')
            else:
                os.system(f'xdg-open "{path}"')
        except Exception as e:
            messagebox.showerror(APP_TITLE, f"No se pudo abrir la carpeta.\n{e}")

    def on_generate(self) -> None:
        mpp18_path = self.var_mpp18.get().strip()
        adm16_path = self.var_adm16.get().strip()
        output_dir = self.var_output_dir.get().strip()
        basename = self.var_basename.get().strip() or DEFAULT_OUTPUT_BASENAME

        # Validaciones básicas
        if not mpp18_path or not os.path.isfile(mpp18_path):
            messagebox.showwarning(APP_TITLE, "Seleccione un archivo MPP18 válido.")
            return
        if not adm16_path or not os.path.isfile(adm16_path):
            messagebox.showwarning(APP_TITLE, "Seleccione un archivo ADM16 válido.")
            return
        if not output_dir:
            messagebox.showwarning(APP_TITLE, "Seleccione una carpeta de salida válida.")
            return

        self._log("\nIniciando unificación...")
        self._log(f"MPP18: {mpp18_path}")
        self._log(f"ADM16: {adm16_path}")
        self._log(f"Salida: {os.path.join(output_dir, basename)}.xlsx / .csv")

        try:
            df_unificado = unify_data(mpp18_path, adm16_path)
            self._log(f"Datos unificados: {df_unificado.shape}")

            xlsx_path, csv_path = export_outputs(df_unificado, output_dir, basename)
            self._log(f"✅ Excel generado: {xlsx_path}")
            self._log(f"✅ CSV generado:   {csv_path}")

            messagebox.showinfo(APP_TITLE, f"Proceso completado.\n\nExcel: {xlsx_path}\nCSV: {csv_path}")
        except Exception as e:
            self._log("❌ Error durante el proceso.")
            self._log(str(e))
            self._log(traceback.format_exc())
            messagebox.showerror(APP_TITLE, f"Ocurrió un error:\n{e}")


def main() -> None:
    root = tk.Tk()
    app = UnificadorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
