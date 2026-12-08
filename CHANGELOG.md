# Registro de cambios de RadiologyModels

Este registro comienza con la preparación de Física RM. Las tareas previstas se consultan en [PLANS.md](PLANS.md) y el método de trabajo en [AGENTS.md](AGENTS.md).

## 2026-12-08 · Aplicación y navegación de Física RM

- Tras la revisión de la portada se retiró el enlace al índice general del contenido de Física RM. La biblioteca ocupa una sección propia en la portada y muestra un aviso mientras no haya capítulos publicados. Se añadió una prueba que distingue el contenido de la página del menú compartido.

- Se publicó el primer commit de documentación (`24de660`) en la rama `FISICA_RM` de GitHub.
- Se registró `FISICARM.apps.FisicarmConfig` en la configuración común que heredan los entornos local y de pruebas. La portada pública `/fisica-rm/` utiliza la ruta con nombre `fisicarm:inicio` y la plantilla compartida.
- Se añadió la pestaña «Física RM», el indicador de página activa y una ilustración SVG decorativa. En móvil se centra el último enlace si queda solo y se permite dividir «CASOS/PORTAL» por la barra.
- Se añadieron pruebas de acceso anónimo sin consultas a la base de datos y de compatibilidad con una entrada sintética en `/rm/fisica/<id>/`. La prueba histórica verifica el enlace y el contenido sin validar el marcado completo por un cierre de encabezado incorrecto ya existente.
- Pasaron las diez pruebas de Django, incluida la de navegación independiente, y el chequeo del sistema. No se detectaron migraciones pendientes. Chrome verificó cuatro páginas a 320, 390, 768 y 1440 px sin desbordamiento horizontal, con navegación por teclado desde Inicio a Física RM. Se bloquearon las llamadas externas en la prueba de navegador.
- Sin cambios en los modelos de datos, dependencias ni despliegue. Persiste el aviso anterior de Dash sobre `pkg_resources`.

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
