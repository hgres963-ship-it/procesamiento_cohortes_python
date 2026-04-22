import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import os


carpeta_resumenes_pdf ='resumenes'


def histograma(valores: pd.Series, titulo: str, leyenda: str) -> plt:
    """
    Crea un histograma a partir de una serie de datos.

    Args:
    valores (pd.Series): Serie de datos para el histograma.
    titulo (str): Título del gráfico.
    leyenda (str): Leyenda para el eje x.

    Returns:
    plt: Objeto plt con el histograma generado.
    """
    # Asumiendo que df es tu DataFrame y 'tipo_doc' es tu columna de interés
    # Ajusta el tamaño de la figura si es necesario
    plt.figure(figsize=(12, 6))
    # Crea un gráfico de barras y guarda la referencia en una variable para luego usarla
    bar_plot = valores.plot(kind='bar', color='skyblue')

    plt.title(titulo, fontsize=15)
    plt.xlabel(leyenda, fontsize=12)
    plt.ylabel('Registros', fontsize=12)
    plt.xticks(rotation=90)  # Rota las etiquetas para que no se superpongan

    # Añade anotaciones en cada barra
    for bar in bar_plot.patches:
        # Usa la altura de la barra para calcular la posición de la etiqueta
        plt.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height(),
                 # El valor de la etiqueta redondeado a 2 decimales
                 round(bar.get_height(), 2),
                 ha='center',
                 va='bottom')

    # Ajusta automáticamente los parámetros de la subtrama para que encaje en la figura
    plt.tight_layout()

    return plt


def generate_line_chart(valores: pd.Series, titulo: str, leyenda: str) -> plt:
    """
    Genera un gráfico de línea a partir de una serie de fechas.

    Args:
    valores (pd.Series): Serie de fechas.
    titulo (str): Título del gráfico.
    leyenda (str): Leyenda para el eje x.

    Returns:
    plt: Objeto plt con el gráfico de línea generado.
    """
    # Convertir serie de fechas a datetime
    valores = pd.to_datetime(valores, format='%d/%m/%Y')

    # Ordenar las fechas y contar las ocurrencias
    conteo_fechas = valores.value_counts().sort_index()

    # Crear la gráfica de línea
    plt.figure(figsize=(12, 6))
    plt.plot(conteo_fechas.index, conteo_fechas.values,
             marker='o', linestyle='-', color='skyblue')

    plt.title(titulo, fontsize=15)
    plt.xlabel(leyenda, fontsize=12)
    plt.ylabel('Registros', fontsize=12)
    plt.xticks(rotation=45)  # Rota las etiquetas para una mejor visualización

    # Ajusta automáticamente los parámetros de la subtrama para que encaje en la figura
    plt.tight_layout()

    return plt


def grafica_tabla(valores: pd.Series, titulo: str, leyenda: str) -> plt:
    """
    Crea una tabla gráfica a partir de una serie de datos.

    Args:
    valores (pd.Series): Serie de datos para la tabla.
    titulo (str): Título de la tabla.
    leyenda (str): Leyenda para la primera columna.

    Returns:
    plt: Objeto plt con la tabla gráfica generada.
    """
    # Convertir pd.Series a DataFrame
    df = valores.reset_index()
    df.columns = ['Programa', 'Registros']

    # Ordenar de forma descente los valores
    df = df.sort_values(by='Registros', ascending=False)

    # Crear la tabla
    plt.figure(figsize=(12, 6))

    plt.table(cellText=df.values, colLabels=df.columns,
              cellLoc='center', loc='center')

    plt.axis('off')  # Oculta los ejes

    plt.tight_layout()

    return plt


def perfilar(df: pd.DataFrame, nombre_pdf: str) -> None:
    """
    Genera un perfil de datos con varios gráficos y los guarda en un archivo PDF.

    Args:
    df (pd.DataFrame): DataFrame con los datos a perfilar.
    nombre_pdf (str): Nombre del archivo PDF a generar.
    """
    figuras = []

    print(f'Resumen tipo_doc: {df["tipo_doc"].value_counts()}')

    plt_doc = histograma(df['tipo_doc'].value_counts(
    ), 'Histograma de Tipo de Documento', 'Tipo de Documento')

    figuras.append(plt_doc)

    plt_programa = histograma(
        df['controlado'].value_counts(), 'Histograma de controlado', 'Controlado')

    figuras.append(plt_programa)

    plt_seguimiento = histograma(df['seguimiento_programa'].value_counts(
    ), 'Histograma de seguimiento', 'seguimiento programa')

    figuras.append(plt_seguimiento)

    # plt_tipo_diagnostico = histograma(df['Tipo de Diagnostico'].value_counts(
    # ), 'Histograma de Tipo de Diagnostico', 'Tipo de Diagnostico')

    # figuras.append(plt_tipo_diagnostico)

    plt_fecha_diagnostico = generate_line_chart(
        df['fecha_diagnostico'], 'Gráfica de Fecha de Diagnóstico', 'Fecha Diagnóstico')

    figuras.append(plt_fecha_diagnostico)

    plt_programas = grafica_tabla(
        df['programa'].value_counts(), 'Tabla de Programas', 'programas')

    figuras.append(plt_programas)

    plt_arhcivos = grafica_tabla(
        df['archivo'].value_counts(), 'Tabla de Archivos', 'Archivos')

    figuras.append(plt_arhcivos)

    resumen_pdf = os.path.join(carpeta_resumenes_pdf, nombre_pdf)

    print(f'Guardando resumen en {resumen_pdf}')
    with PdfPages(resumen_pdf) as pdf:
        for fig in figuras:
            pdf.savefig()  # Guarda la figura en el PDF
            fig.close()  # Cierra la figura para liberar memoria

    # Abrir el PDF generado
    os.startfile(resumen_pdf)


if __name__ == '__main__':
    df = pd.read_csv('consolidado_limpio.txt', dtype='str', sep='|')

    nombre_pdf = r'G:\.shortcut-targets-by-id\1wT-pRaNOECz6KC5hndveeLOIGY381o4T\Alteryx\Proyectos\74. Cohortes\04.Salidas\Resumenes_pdf\resumen_cohortes_202108.pdf'

    perfilar(df, nombre_pdf)
