import re
import unicodedata
import duckdb


def to_snake_case(text: str) -> str:
    text = (
        unicodedata.normalize("NFKD", str(text))
        .encode("ascii", "ignore")
        .decode("utf-8")
    )
    text = re.sub(r"[^a-z0-9]+", "_", text.lower().strip())
    return re.sub(r"_+", "_", text).strip("_")


archivo_entrada = "2021-12-31_utf8.csv"
archivo_salida = "datos_normalizados_db.csv"

con = duckdb.connect()

# 1. Leer la estructura del CSV ya en UTF-8
rel = con.read_csv(
    archivo_entrada,
    all_varchar=True,
    ignore_errors=False,
)

# 2. Generar los alias en snake_case para cada columna
columnas_sql = []
for col in rel.columns:
    col_limpia = to_snake_case(col)
    col_orig_escapada = col.replace('"', '""')
    columnas_sql.append(f'"{col_orig_escapada}" AS "{col_limpia}"')

select_clause = ", ".join(columnas_sql)

# 3. Verificar conteo exacto antes de exportar
total_filas = con.execute(
    f"SELECT COUNT(*) FROM read_csv('{archivo_entrada}', all_varchar=True)"
).fetchone()[0]
print(f"Registros leídos exactamente: {total_filas:,}")

# 4. Exportar el CSV limpio y escapado correctamente
con.execute(f"""
    COPY (
        SELECT {select_clause}
        FROM read_csv('{archivo_entrada}', all_varchar=True)
    ) TO '{archivo_salida}' (HEADER, DELIMITER ',', QUOTE '"', ESCAPE '"');
""")

print("¡Exportación completada con éxito!")