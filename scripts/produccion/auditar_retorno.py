"""8.7.4 · Solo lectura desde SSH con Python 3.8 de la web anterior."""
import ast
import json
import os
from pathlib import Path
import re
import sys


def consultar():
    from dotenv import load_dotenv
    load_dotenv("secrets/.env")
    import django
    import django_plotly_dash
    from django.db import connection, transaction

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Webb.settings")
    django.setup()
    resumen = {}
    archivo = Path(django_plotly_dash.__file__).parent / "migrations/0003_auto_20230611_0957.py"
    resumen["archivo_dash"] = archivo.is_file()
    if archivo.is_file():
        # Inspeccionar los nombres de las operaciones, sin ejecutar el fichero ni devolver literales libres.
        arbol = ast.parse(archivo.read_text())
        resumen["operaciones"] = [
            [n.func.attr] + [k.value.value for k in n.keywords if k.arg in ("model_name", "name")
                             and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str)
                             and k.value.value.isidentifier()]
            for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name) and n.func.value.id == "migrations"]
    with transaction.atomic(), connection.cursor() as c:
        c.execute("SET TRANSACTION READ ONLY")
        c.execute("SET LOCAL statement_timeout = '5s'")
        c.execute("""SELECT has_schema_privilege('public','USAGE'),
                     has_schema_privilege('public','CREATE'),
                     count(*), count(*) FILTER (WHERE pg_has_role(relowner, 'USAGE')),
                     count(*) FILTER (WHERE has_table_privilege(oid,'SELECT')
                     AND has_table_privilege(oid,'INSERT') AND has_table_privilege(oid,'UPDATE')
                     AND has_table_privilege(oid,'DELETE'))
                     FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind='r'""")
        resumen["uso_creacion_tablas_propiedad_crud"] = c.fetchone()
        c.execute("""SELECT count(*),count(*) FILTER (WHERE has_sequence_privilege(oid,'USAGE'))
                     FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind='S'""")
        resumen["secuencias_uso"] = c.fetchone()
    sitios = list(Path("/etc/nginx/sites-enabled").glob("*"))
    resumen["sitios"] = len(sitios)
    for sitio in sitios:
        contenido = re.sub(r"#.*", "", sitio.read_text())
        if "radiologymodels.com" in contenido:
            resumen["nginx"] = [s.strip() for s in contenido.splitlines() if re.fullmatch(
                r"\s*(listen|server_name|proxy_pass|include|ssl_certificate|ssl_certificate_key|ssl_dhparam|"
                r"client_max_body_size|return|root|alias|location) [a-zA-Z0-9._:/~$= {\[\]-]+;?\s*", s)
                and "@" not in s]
            resumen["directivas"] = sorted(set(re.findall(r"^\s*([a-z_]+)\s", contenido, re.M)))
    resumen["acl"] = Path("/usr/bin/setfacl").is_file()
    return resumen


if __name__ == "__main__":
    try:
        print(json.dumps(consultar()))
    except Exception as error:
        sys.exit("Auditoría incompleta: " + type(error).__name__)
