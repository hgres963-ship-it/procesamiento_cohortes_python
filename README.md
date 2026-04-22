# Sistema de Procesamiento de Cohortes Médicas

Este proyecto es una aplicación completa para el procesamiento automatizado de datos de cohortes médicas. Permite la consolidación, limpieza, validación y análisis de datos de pacientes a partir de archivos Excel, generando reportes y cargando los datos procesados en una base de datos Oracle.

## Características Principales

- **📁 Consolidación de Archivos**: Procesa múltiples archivos Excel de diferentes programas de salud
- **🧹 Limpieza Avanzada de Datos**: Validación y normalización de tipos de documento, fechas, diagnósticos y más
- **✅ Validación de Calidad**: Verificación de formatos, rangos de fechas y códigos diagnósticos
- **📊 Generación de Reportes**: Creación automática de reportes PDF con análisis estadísticos
- **💾 Integración con Oracle**: Carga automática de datos limpios a base de datos Oracle
- **🔄 Ejecución de Procedimientos**: Automatización de procedimientos almacenados
- **📝 Registro de Actividades**: Sistema completo de logging y seguimiento de errores
- **🔍 Gestión de Errores**: Identificación y exportación de registros con problemas

## Requisitos del Sistema

### Dependencias de Python

El proyecto utiliza las siguientes librerías principales:

- **pandas** (2.2.3): Manipulación y análisis de datos
- **openpyxl** (3.1.5): Lectura y escritura de archivos Excel
- **SQLAlchemy** (2.0.38): ORM para interacción con bases de datos
- **cx_Oracle** (8.3.0): Driver para conexión con Oracle Database
- **matplotlib** (3.10.1): Creación de gráficos y visualizaciones
- **Unidecode** (1.3.8): Normalización de caracteres especiales y acentos
- **python-dateutil** (2.9.0): Manejo avanzado de fechas

### Entorno de Ejecución

- Python 3.8 o superior
- Oracle Client instalado (para cx_Oracle)
- Acceso a base de datos Oracle
- Windows (el script usa rutas específicas de Windows)

## Instalación

1. Clona este repositorio:

   ```bash
   git clone <URL-del-repositorio>
   ```

2. Navega al directorio del proyecto:

   ```bash
   cd procesamiento_cohortes_python
   ```

3. (Opcional pero recomendado) Crea un entorno virtual:

   ```bash
   python -m venv env
   ```

4. Activa el entorno virtual:

   - En Windows:

     ```bash
     .\env\Scripts\activate
     ```

   - En macOS/Linux:

     ```bash
     source env/bin/activate
     ```

5. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

## Configuración

### Archivo de Configuración

Antes de ejecutar el proyecto, crea un archivo `config.ini` en la raíz del directorio con las credenciales de la base de datos Oracle:

```ini
[oracle]
host = tu_host
port = tu_puerto
service_name = tu_service_name
user = tu_usuario
password = tu_contraseña
```

### Estructura de Archivos de Entrada

Los archivos Excel de entrada deben contener las siguientes columnas obligatorias:

- `tipo_doc`: Tipo de documento de identificación
- `num_doc`: Número de documento
- `cod_cie10`: Código CIE-10 del diagnóstico
- `fecha_diagnostico`: Fecha del diagnóstico
- `programa`: Nombre del programa de salud
- `sub_clasificacion`: Subclasificación del programa
- `periodo`: Periodo de reporte
- `seguimiento_programa`: Indicador de seguimiento (SI/NO)
- `controlado`: Estado de control del paciente

## Uso

### Ejecución Principal

Para ejecutar el procesamiento completo:

```bash
python main.py
```

### Configuración de Rutas

Por defecto, el script busca archivos en:

```text
G:\.shortcut-targets-by-id\[ID]\Adjunto de Archivo Excel (File responses)
```

Para cambiar la ruta, modifica la variable `ruta_default` en `main.py`.

## Arquitectura del Sistema

### Flujo Principal de Procesamiento

1. **Validación de Estructura**: Verifica que todos los archivos Excel tengan las columnas requeridas
2. **Consolidación**: Combina todos los archivos en un DataFrame unificado
3. **Limpieza de Datos**: Aplica múltiples transformaciones y validaciones
4. **Generación de Reportes**: Crea análisis estadísticos en formato PDF
5. **Carga a Base de Datos**: Inserta datos limpios en Oracle
6. **Ejecución de Procedimientos**: Ejecuta stored procedures para procesamiento final
7. **Registro de Logs**: Documenta todo el proceso y errores encontrados

## Documentación de Módulos

### 📄 main.py
**Módulo principal que orquesta todo el proceso**

- Punto de entrada del sistema
- Coordina la ejecución secuencial de todos los módulos
- Maneja el flujo de datos entre componentes
- Gestiona la medición de tiempos de ejecución
- Define las columnas esperadas en los archivos de entrada

**Funciones principales:**
- `main(ruta)`: Función principal que ejecuta el proceso completo

### 🔗 consolidar_archivo_cohorte.py
**Gestión y validación de archivos Excel**

- Busca y lista archivos Excel en directorios
- Valida la estructura de columnas de cada archivo
- Detecta archivos con problemas de formato
- Prepara archivos para el procesamiento

**Funciones principales:**
- `leer_archivos_excel(ruta)`: Busca archivos Excel en la ruta especificada
- `estructura_archivos_cohortes(ruta, columnas_esperadas)`: Valida estructura de archivos

### 🧹 limpiar_consolidado.py
**Motor de limpieza y transformación de datos**

Este módulo contiene la lógica más compleja del sistema con múltiples funciones de limpieza:

**Funciones de limpieza específicas:**
- `limpiezas_generales(df)`: Normalización básica (mayúsculas, espacios)
- `limpiar_tipo_documento(df, col)`: Estandarización de tipos de identificación
- `limpiar_numero_documento(df, col)`: Limpieza de caracteres especiales en números
- `verificar_dx(df, col)`: Validación de códigos CIE-10
- `limpiar_fecha(df, col)`: Validación y formato de fechas
- `limpiar_programa(df, col)`: Normalización de nombres de programas
- `limpiar_sub_clasificacion(df, col)`: Estandarización de subclasificaciones
- `limpiar_seguimiento_programa(df, col)`: Validación de valores SI/NO
- `limpiar_controlado(df, col)`: Normalización de estados de control
- `asignar_periodo(df, col)`: Asignación automática de periodo

**Funciones de utilidad:**
- `quitar_acentos(texto)`: Remoción de caracteres especiales
- `obtener_periodo_vencido()`: Cálculo del periodo anterior
- `limpiar_datos(df)`: Función principal que aplica todas las limpiezas

### 📊 perfilamiento_pdf.py
**Generación de reportes y análisis estadísticos**

- Crea visualizaciones de los datos procesados
- Genera reportes en formato PDF
- Proporciona análisis estadísticos descriptivos

**Funciones de visualización:**
- `histograma(valores, titulo, leyenda)`: Gráficos de barras para variables categóricas
- `generate_line_chart(valores, titulo, leyenda)`: Gráficos de línea para fechas
- `grafica_tabla(valores, titulo, leyenda)`: Tablas de frecuencias
- `perfilar(df, nombre_pdf)`: Función principal que genera el reporte completo

### 🗄️ operaciones_base_oracle.py
**Interfaz con la base de datos Oracle**

- Gestiona todas las operaciones de base de datos
- Maneja conexiones y transacciones
- Ejecuta procedimientos almacenados

**Funciones principales:**
- `coneccion_oracle()`: Conexión SQLAlchemy para operaciones con pandas
- `conexion_oracle_directa()`: Conexión directa cx_Oracle para procedimientos
- `insercion_datos_cohortes_oracle(df)`: Carga masiva de datos
- `ejecutar_procedimiento_oracle()`: Ejecución de stored procedures
- `exportar_datos_oracle(periodo)`: Exportación de datos procesados

### 📋 obtener_parametricas.py
**Obtención de datos de referencia**

- Consulta tablas paramétricas de la base de datos
- Obtiene listas de usuarios válidos y fallecidos
- Proporciona datos de referencia para validaciones

**Funciones principales:**
- `obtener_us_finales(periodo)`: Usuarios activos en el periodo
- `obtener_us_fallecidos()`: Lista de usuarios fallecidos

### 📝 log.py
**Sistema de registro y auditoría**

- Registra eventos del sistema
- Documenta errores y warnings
- Proporciona trazabilidad del proceso

**Funciones principales:**
- `registrar_log(registros, inicio, fin)`: Registro de ejecución completa

## Estructura del Proyecto

```text
procesamiento_cohortes_python/
│
├── 📁 Archivos principales
│   ├── main.py                          # Punto de entrada del sistema
│   ├── consolidar_archivo_cohorte.py    # Validación y consolidación de archivos
│   ├── limpiar_consolidado.py           # Motor de limpieza de datos
│   ├── obtener_parametricas.py          # Consultas a tablas de referencia
│   ├── operaciones_base_oracle.py       # Interfaz con base de datos Oracle
│   ├── perfilamiento_pdf.py             # Generación de reportes PDF
│   └── log.py                           # Sistema de logging
│
├── 📁 Configuración
│   ├── config.ini                       # Credenciales de base de datos
│   └── requirements.txt                 # Dependencias de Python
│
├── 📁 Datos de referencia
│   └── parametricas/
│       ├── programas.csv                # Lista de programas válidos
│       └── tipo_identificacion.csv      # Tipos de documento válidos
│
├── 📁 Salidas del sistema
│   ├── resumenes/                       # Reportes PDF generados
│   ├── file_errors/                     # Archivos con errores detectados
│   └── __pycache__/                     # Cache de Python
│
├── 📁 Análisis y desarrollo
│   ├── analisis_cohortes.ipynb          # Notebook de análisis exploratorio
│   ├── pruebas_mft.ipynb               # Notebook de pruebas
│   └── test_cohortes/                   # Datos de prueba
│
└── 📁 Entorno virtual
    └── env/                             # Entorno virtual de Python
```

## Proceso de Limpieza de Datos

### Validaciones Implementadas

#### 1. Validación de Tipos de Documento
- Estandarización de códigos (D → CD, E → CE, etc.)
- Validación contra tabla paramétrica de tipos permitidos
- Eliminación de documentos con más de 3 caracteres

#### 2. Limpieza de Números de Documento
- Remoción de caracteres especiales y espacios
- Eliminación del carácter Chr(160)
- Conservación solo de caracteres alfanuméricos

#### 3. Validación de Códigos CIE-10
- Verificación de longitud exacta (4 caracteres)
- Marcado de diagnósticos no conformes

#### 4. Validación de Fechas
- Conversión a formato estándar DD/MM/YYYY
- Rechazo de fechas futuras
- Rechazo de fechas anteriores a 1901
- Manejo de formatos mixtos de fecha

#### 5. Normalización de Programas
- Remoción de caracteres especiales y acentos
- Estandarización de nombres de programas
- Validación contra tabla paramétrica

#### 6. Validación de Estados
- Normalización de valores SI/NO para seguimiento
- Estandarización de estados de control (CONTROLADO/NO CONTROLADO/NO APLICA)

## Gestión de Errores

### Tipos de Errores Detectados

1. **Errores de Estructura**: Archivos sin columnas requeridas
2. **Errores de Formato**: Datos que no cumplen formatos esperados
3. **Errores de Validación**: Valores fuera de rangos permitidos
4. **Errores de Referencia**: Códigos no encontrados en tablas paramétricas

### Archivos de Errores

Los registros con problemas se exportan a:
- `file_errors/`: Archivos Excel con registros problemáticos por archivo
- Cada archivo conserva su nombre original con extensión .xlsx
- Incluye columna de descripción de errores encontrados

## Reportes Generados

### Resumen PDF

El sistema genera automáticamente un reporte PDF que incluye:

1. **Histograma de Tipos de Documento**: Distribución de tipos de identificación
2. **Histograma de Estados de Control**: Distribución de pacientes controlados
3. **Histograma de Seguimiento**: Análisis de seguimiento por programa
4. **Gráfico de Fechas de Diagnóstico**: Evolución temporal de diagnósticos
5. **Tabla de Programas**: Frecuencia por programa de salud
6. **Tabla de Archivos**: Resumen de archivos procesados

### Logs del Sistema

- **Archivo de Log**: Registro completo de ejecuciones
- **Información Registrada**:
  - Fecha y hora de inicio/fin
  - Número de registros procesados
  - Duración del procesamiento
  - Errores encontrados

## Base de Datos Oracle

### Tablas Utilizadas

#### Tablas de Entrada (Paramétricas)
- `TBL_OPE_US_FINALES_2025`: Usuarios activos por periodo
- `TBL_OPE_US_FALLECIDOS`: Usuarios fallecidos
- Archivos CSV locales para validación de programas y tipos de documento

#### Tablas de Proceso
- `tbl_ope_cohorte_cargue`: Tabla temporal para carga de datos

#### Procedimientos Almacenados
- `CRUCE_COHORTES_CARGUE`: Procesamiento final de datos cargados

### Operaciones de Base de Datos

1. **Truncate**: Limpia tabla de carga antes de insertar nuevos datos
2. **Insert Masivo**: Carga datos en lotes de 100,000 registros
3. **Ejecución de SP**: Ejecuta procedimiento de cruce y validación final

## Configuración Avanzada

### Rutas Configurables

Para modificar las rutas del sistema, edita las siguientes variables en los archivos correspondientes:

```python
# main.py
ruta_default = Path(r"G:\.shortcut-targets-by-id\[ID]\Adjunto de Archivo Excel")

# limpiar_consolidado.py
ruta_errores_excel = r"G:\.shortcut-targets-by-id\[ID]\errores.xlsx"

# perfilamiento_pdf.py
carpeta_resumenes_pdf = 'resumenes'
```

### Parametrización de Validaciones

#### Columnas Requeridas
```python
COLUMNAS_ESPERADAS = [
    "tipo_doc", "num_doc", "cod_cie10", "fecha_diagnostico",
    "programa", "sub_clasificacion", "periodo", "seguimiento_programa", "controlado"
]
```

#### Reemplazos de Tipos de Documento
```python
reemplazos = {'D': 'CD', 'E': 'CE', 'CUB': 'CU', 'PPT': 'PT', 'CNV': 'CN'}
```

## Monitoreo y Troubleshooting

### Indicadores de Rendimiento

- **Tiempo de Procesamiento**: Medido desde inicio hasta fin
- **Registros Procesados**: Contador total de registros válidos
- **Tasa de Error**: Porcentaje de registros con problemas
- **Archivos Procesados**: Número de archivos Excel procesados exitosamente

### Problemas Comunes

#### Error de Conexión a Oracle
- Verificar credenciales en `config.ini`
- Confirmar instalación de Oracle Client
- Validar conectividad de red

#### Archivos No Encontrados
- Verificar existencia de la ruta configurada
- Confirmar permisos de lectura en el directorio
- Validar formato Excel (.xlsx) de los archivos

#### Errores de Memoria
- Procesar archivos en lotes más pequeños
- Aumentar memoria disponible para Python
- Optimizar el chunksize en operaciones de base de datos

### Logs de Depuración

Para habilitar logs detallados, modifica el nivel de logging en `log.py`:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Mantenimiento

### Actualización de Paramétricas

1. **Programas**: Actualizar `parametricas/programas.csv` con nuevos programas
2. **Tipos de Documento**: Modificar `parametricas/tipo_identificacion.csv`
3. **Validaciones**: Ajustar funciones en `limpiar_consolidado.py`

### Backup y Recuperación

- **Datos de Entrada**: Mantener backup de archivos Excel originales
- **Configuración**: Respaldar `config.ini` (sin credenciales en repositorio)
- **Logs**: Archivar logs antiguos periódicamente
- **Base de Datos**: Coordinar con DBA para backups de tablas Oracle

## Contribución

### Estructura de Commits

- `feat:` Nueva funcionalidad
- `fix:` Corrección de errores
- `docs:` Actualización de documentación
- `refactor:` Refactorización de código
- `test:` Adición de pruebas

### Desarrollo Local

1. Fork del repositorio
2. Crear rama de feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit de cambios: `git commit -m 'feat: agregar nueva validación'`
4. Push a la rama: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

## Licencia

Este proyecto está desarrollado para uso interno de Keralty. Consultar con el equipo de desarrollo para términos de uso y distribución.

## Contacto

Para soporte técnico o consultas sobre el sistema:

- **Equipo de Desarrollo**: [Información de contacto]
- **Documentación Técnica**: Ver notebooks en `/analisis_cohortes.ipynb`
- **Issues**: Reportar problemas en el sistema de tickets interno
