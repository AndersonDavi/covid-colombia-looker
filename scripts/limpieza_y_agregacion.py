# Limpia el CSV del INS (corte 31-dic-2021) y lo agrupa para Looker.
# Entrada: datos_normalizados_db.csv (sale de normalizar_columnas.py)
# Salida: casos_agregados.csv, una fila por mes / departamento / rango de edad / sexo
#
# El original son 5,1 millones de filas (~1 GB) y no cabe en Sheets, por eso se agrupa.
# Los totales de casos y muertes quedan iguales, se revisa al final.
#
# uso: python limpieza_y_agregacion.py datos_normalizados_db.csv casos_agregados.csv

import sys
import duckdb

entrada, salida = sys.argv[1], sys.argv[2]
db = duckdb.connect()

# todo como texto para que no se pierdan filas al leer
db.execute(f"create table crudo as select * from read_csv('{entrada}', all_varchar=true)")

# - recuperado/estado/ubicacion vienen con espacios y mayusculas mezcladas ('Leve ', 'leve', 'LEVE')
# - fechas en formato d/m/aaaa h:mm:ss
# - edad: unidad_medida 1 = años, 2 = meses, 3 = dias -> los bebes quedan en 0
# - muerto = recuperado 'Fallecido'. No uso fecha_muerte porque trae muertes por otras causas
db.execute("""
create table casos as
select
    strptime(split_part(fecha_hoy_casos, ' ', 1), '%d/%m/%Y')::date as fecha,
    try_strptime(split_part(fecha_inicio_sintomas, ' ', 1), '%d/%m/%Y')::date as f_sintomas,
    try_strptime(split_part(fecha_diagnostico, ' ', 1), '%d/%m/%Y')::date as f_diagnostico,
    departamento::int as departamento,
    trim(departamento_nom) as departamento_nom,
    case when trim(unidad_medida) = '1' then edad::int else 0 end as edad,
    upper(trim(sexo)) as sexo,
    (lower(trim(recuperado)) = 'fallecido')::int as muerto
from crudo
""")

# dias de sintomas a diagnostico: solo 0 a 60, lo demas son fechas mal digitadas
db.execute("""
alter table casos add column dias int;
update casos set dias = date_diff('day', f_sintomas, f_diagnostico)
where date_diff('day', f_sintomas, f_diagnostico) between 0 and 60;
""")

total, muertos = db.execute("select count(*), sum(muerto) from casos").fetchone()
print(f"casos: {total:,}  muertes: {muertos:,}  letalidad: {100 * muertos / total:.2f}%")

# edad queda como el inicio del rango (0, 10, ..., 80 = 80+) y unidad_medida = 1
# para que los campos calculados de Looker sigan igual
db.execute(f"""
copy (
    select
        strftime(date_trunc('month', fecha), '%Y-%m-%d') as fecha_reporte_web,
        departamento,
        any_value(departamento_nom) as departamento_nom,
        least(edad // 10 * 10, 80) as edad,
        1 as unidad_medida,
        sexo,
        count(*) as casos,
        sum(muerto) as muertes,
        coalesce(sum(dias), 0) as dias_suma,
        count(dias) as dias_n
    from casos
    group by all
    order by 1, 2, 4, 6
) to '{salida}' (header, delimiter ',')
""")

# revisar que no se perdio nada al agrupar
filas, c, m = db.execute(f"select count(*), sum(casos), sum(muertes) from read_csv('{salida}')").fetchone()
assert c == total and m == muertos, "los totales no cuadran"
print(f"{salida}: {filas:,} filas, totales ok")
