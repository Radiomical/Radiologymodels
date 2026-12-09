"""Operación histórica compartida por las ocho migraciones de compatibilidad.

Mantener este módulo estable. Usar siempre el registro de modelos de la migración.
El default de Django 4.2 se aplica en Python, pero la aplicación anterior ni
siquiera incluye editor_origen en sus INSERT. PostgreSQL debe cubrir esa omisión.
"""


def cambiar(apps, schema_editor, aplicacion, modelos, activar):
    conexion = schema_editor.connection
    if conexion.vendor != "postgresql":
        # El retorno solo se plantea en PostgreSQL. No reconstruir tablas de SQLite.
        return
    with conexion.cursor() as cursor:
        # Cada migración es atómica. No mantener la cola de bloqueos indefinidamente.
        cursor.execute("SET LOCAL lock_timeout = '5s'")
        for nombre in modelos:
            modelo = apps.get_model(aplicacion, nombre)
            tabla = schema_editor.quote_name(modelo._meta.db_table)
            campo = modelo._meta.get_field("editor_origen")
            columna = schema_editor.quote_name(campo.column)
            cursor.execute(f"LOCK TABLE {tabla} IN ACCESS EXCLUSIVE MODE")
            cursor.execute("""
                SELECT pg_get_expr(d.adbin, d.adrelid)
                FROM pg_attribute a LEFT JOIN pg_attrdef d
                  ON d.adrelid = a.attrelid AND d.adnum = a.attnum
                WHERE a.attrelid = %s::regclass AND a.attname = %s AND NOT a.attisdropped
            """, [tabla, campo.column])
            previa = cursor.fetchone()
            esperada = None if activar else "'historico'::character varying"
            if previa != (esperada,):
                raise RuntimeError(f"Revisar el valor predeterminado de {tabla}.{columna}.")
            # No reescribir filas ni sustituir valores explícitos enviados por Tiptap.
            accion = "SET DEFAULT 'historico'" if activar else "DROP DEFAULT"
            schema_editor.execute(f"ALTER TABLE {tabla} ALTER COLUMN {columna} {accion}")
