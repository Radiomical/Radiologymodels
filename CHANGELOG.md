# Registro de cambios de RadiologyModels

Este registro comienza con la preparación de Física RM. Las tareas previstas se consultan en [PLANS.md](PLANS.md) y el método de trabajo en [AGENTS.md](AGENTS.md).

## 2026-12-08 · Preparación local de Física RM

### Trabajo realizado

- Se comprobó que la rama local `main` estaba limpia y coincidía con GitHub en `c269782` («Funcionamiento del buscador»).
- Se creó y activó la rama local `FISICA_RM` desde esa versión.
- Se prepararon el plan de desarrollo y este registro en la raíz de `webpage/`.
- Se adaptaron las instrucciones locales en [AGENTS.md](AGENTS.md) y se conservó el archivo original de la carpeta superior.
- Se revisaron los tres documentos con el propietario y se reunieron en el primer commit local de documentación de la rama.

### Decisiones recogidas en el plan

- Priorizar CKEditor para editar textos desde Django Admin y revisar su seguridad antes de integrarlo.
- Permitir que el administrador seleccione un experimento por nombre y lo coloque entre bloques de texto. Reutilizar el mismo simulador en el laboratorio.
- Documentar el código en español y agrupar pasos relacionados en una sola autorización, con explicaciones breves y revisión al final del bloque.

### Alcance

Esta entrega solo prepara la rama y la documentación. No incorpora código de aplicación, migraciones, cambios científicos ni contenido multimedia. No requiere operaciones sobre bases de datos ni despliegue.
