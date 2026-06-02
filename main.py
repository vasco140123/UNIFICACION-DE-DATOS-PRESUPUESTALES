import pandas as pd
import argparse
import subprocess
import sys

# ==========================
# 1. ARCHIVOS DE ENTRADA
# ==========================
mpp18_file = "MPP18.xlsx"   # Certificaciones
adm16_file = "ADM16.xlsx"   # Expedientes

# ==========================
# 2. CARGAR DATOS
# ==========================
mpp18 = pd.read_excel(mpp18_file)
adm16 = pd.read_excel(adm16_file)

print("Datos MPP18:", mpp18.shape)
print("Datos ADM16:", adm16.shape)

# ==========================
# 3. MAPEO DE COLUMNAS
# ==========================
# Ajusta según los nombres exactos en tus archivos reales
map_mpp18 = {
    "monto": "monto_certificado",
    "glosa": "detalle_gasto"
}

map_adm16 = {
    "monto_comp_anual": "compromiso",
    "monto_devengado": "devengado",
    "monto_girado": "girado"
}

# Renombrar columnas para consistencia
mpp18 = mpp18.rename(columns=map_mpp18)
adm16 = adm16.rename(columns=map_adm16)

# ==========================
# 4. UNIFICACIÓN
# ==========================
# Claves de unión (ajusta si en tus datos son distintas)
keys = ["ano_eje", "certificado"]

df_unificado = pd.merge(
    mpp18,
    adm16,
    on=keys,
    how="outer",   # outer -> no se pierde ningún dato
    suffixes=("_mpp18", "_adm16")
)

print("Datos unificados:", df_unificado.shape)

# ==========================
# 5. LIMPIEZA DE TIPOS
# ==========================
# Convertir todo a texto para evitar errores en Excel
for col in df_unificado.columns:
    df_unificado[col] = df_unificado[col].astype(str)

# ==========================
# 6. EXPORTAR RESULTADOS
# ==========================
# Excel
output_xlsx = "Data_Unificada.xlsx"
df_unificado.to_excel(output_xlsx, index=False, engine="openpyxl")
print(f"✅ Archivo Excel generado: {output_xlsx}")

# CSV (respaldo)
output_csv = "Data_Unificada.csv"
df_unificado.to_csv(output_csv, index=False, encoding="utf-8-sig")
print(f"✅ Archivo CSV generado: {output_csv}")

def _run_generate_diagrams():
    """Convenience helper that runs the generator script from the project root."""
    try:
        subprocess.check_call([sys.executable, 'scripts/generate_diagrams.py'])
        print('✅ Diagrams generation script executed')
    except subprocess.CalledProcessError as e:
        print('⚠️ Error running diagram generator:', e)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Main ETL and utility script')
    parser.add_argument('--generate-diagrams', action='store_true', help='Generates diagrams and charts in diagrams/')
    args = parser.parse_args()
    if args.generate_diagrams:
        _run_generate_diagrams()
