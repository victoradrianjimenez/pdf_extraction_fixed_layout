import pdfquery
from pprint import pprint
from datetime import date

import fitz  # PyMuPDF
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np


PDF_PATH = "./test.pdf"


# ---------- CASTS ----------

def cast_int(x: str) -> int:
    try:
        return int(x.strip())
    except ValueError:
        pass

def cast_float(x: str) -> float:
    try: 
        return float(
            x.strip()
            .replace('$', '')
            .replace(' ', '')
            .replace('.', '')
            .replace(',', '.')
        )
    except ValueError:
        return None

def cast_month_year(x: str) -> date:
    date_elements = x.strip().split('/')
    if len(date_elements) != 2:
        return None
    return date(cast_int(date_elements[1]), cast_int(date_elements[0]), 1)


# ---------- PARSERS ----------

def parse_str(elements) -> str:
    if not elements:
        return None
    return ''.join([e.text.strip() if e.text is not None else '' for e in elements])

def parse_int(elements) -> int:
    elements = [e for e in elements if e.text]
    if not elements:
        return None
    return cast_int(elements[0].text)

def parse_float(elements) -> float:
    elements = [e for e in elements if e.text]
    if not elements:
        return None
    return cast_float(elements[0].text)

def parse_date(elements) -> date:
    elements = [e for e in elements if e.text]
    if not elements:
        return None
    date_elements = elements[0].text.strip().split('/')
    if len(date_elements) < 3:
        return None
    return date(cast_int(date_elements[2]), cast_int(date_elements[1]), cast_int(date_elements[0]))

def parse_evolucion_consumo(elements) -> dict:
    texts = [e.text.strip() for e in elements if e.text]
    n = len(texts) // 2
    values = [cast_float(texts[i]) for i in range(n)]
    keys = [cast_month_year(texts[i+n]) for i in range(n)]
    keys.sort()
    return dict(zip(keys, values))

def parse_recargo(elements) -> tuple[str, str]:
    texts = [e.text.strip() for e in elements if e.text]
    n = len(texts) // 2
    return {texts[i].strip(): cast_float(texts[i+n]) for i in range(n)}

def parse_list_str_float(elements) -> list[str, float]:
    elements = [e for e in elements if e.text]
    grouped = {}  # Agrupar elements por linea
    for i, v in enumerate(elements):
        grouped.setdefault(v.attrib['y0'], []).append(v)
    data = {} # Extraer campos
    for i, v in grouped.items():
        v.sort(key=lambda x: float(x.attrib['x0']))
        if len(v) > 1:
            key = "".join([j.text.strip() for j in v[:-1]])
            value = v[-1].text.strip()
        else:
            key = v[0].text.strip()
            value = ''
        if key:
            data[key] = cast_float(value)
    return data

# ---------- CORE ----------

metadata_T1R = {
    'Apellido y Nombre': (20.709,719.021,209.100,769.618, parse_str),
    'DNI / CUIT / CUIL': (209.100,750.779,297.913,769.618, parse_int),
    'Condición IVA': (209.100,720.098,297.913,741.628, parse_str),
    'Domicilio de Cobro': (20.709,688.341,209.100,708.256, parse_str),
    'Localidad_1': (209.100,688.341,297.913,708.256, parse_str),
    'Domicilio de Suministro': (20.709,657.121,210.177,677.575, parse_str),
    'Localidad_2': (210.177,657.121,297.913,677.575, parse_str),
    'Detalle de Consumo de Energía': (20.709,591.454,297.913,646.356, parse_str),
    'Evolución del Consumo': (20.709,498.873,297.913,579.612, parse_evolucion_consumo),
    'Factura Nro': (481.460,806.2,578.885,818.600, parse_str),
    'Servicio': (303.834,758.314,389.956,778.230, parse_int),
    'Vencimiento': (394.800,758.853,577.809,776.615, parse_date),
    'Corte de Suministro': (486.304,758.853,577.809,776.615, parse_date),
    'Total Factura': (303.834,727.634,394.000,745.396, parse_float),
    'Total a Pagar': (487.381,727.634,578.347,745.396, parse_float),
    'Administración': (303.834,688.341,394.800,705.027, parse_str),
    'Sucursal': (394.800,688.341,466.389,705.027, parse_str),
    'Zona': (466.389,688.341,500.299,705.027, parse_int),
    'Mza': (500.299,688.341,535.286,705.027, parse_int),
    'Lado': (535.286,688.341,578.347,705.027, parse_int),
    'Distrito': (303.834,657.660,340.974,675.422, parse_int),
    'Ruta': (340.974,657.660,379.191,675.422, parse_int),
    'Folio': (379.191,657.660,415.254,675.422, parse_int),
    'Tarifa': (415.254,657.660,450.779,675.422, parse_str),
    'Lect. x': (450.779,657.660,486.304,675.422, parse_float),
    'Medidor Nro': (486.304,657.660,578.347,675.422, parse_int),
    'Fecha de Emisión': (303.834,626.979,395.338,644.741, parse_date),
    'Período': (395.338,626.979,486.304,644.741, parse_str),
    'Próximo Vencimiento': (486.304,626.979,578.885,644.741, parse_date),
    'Fecha de Lectura - Actual': (370.578,599.528,475.001,614.061, parse_date),
    'Fecha de Lectura - Anterior': (475.001,599.528,578.885,614.061, parse_date),
    'Observaciones': (303.834,498.873,578.885,587.148, parse_str),
    'Energía Eléctrica': (20.250,326.750,298.500,476.1, parse_list_str_float),
    'EDET INFORMA': (20.250,113.000,298.500,316.250, parse_list_str_float), 
    'Otros Conceptos': (302.250,326.000,580.500,474.8, parse_list_str_float),
    'Impuestos y Tasas': (302.250,196.250,580.500,303.9, parse_list_str_float),
    'Total Factura_2': (370.578,168.919,579.423,193.679, parse_float),
    'Descripción de la Deuda': (303.834,110.787,435.708,157.077, parse_str),
    'Recargo': (471.0,111.6,577.809,144.697, parse_recargo),
    'Servicio_2': (303.750,76.250,372.750,100.250, parse_int),
    'Período_2': (372.750,76.250,440.014,100.250, parse_str),
    'Factura Nro_2': (440.014,76.250,508.911,100.250, parse_str),
    'Vencimiento_2': (508.911,76.250,578.885,100.250, parse_date),
    'Total Factura_3': (303.834,42.966,394.800,66.111, parse_float),
    'Total a Pagar_2': (486.304,42.966,578.885,66.111, parse_float)
}

def parse(pdf_path, metadata):
    pdf = pdfquery.PDFQuery(pdf_path)
    pdf.load()
    page = 1
    tag = '*'
    dx = dy = 5
    return {s: fn(pdf.extract([
            ('with_parent', f'LTPage[pageid="{page}"]'),
            ('elements', f'{tag}:in_bbox("{x0-dx},{y0-dy},{x1+dx},{y1+dy}")')
        ]).get('elements')) for s, (x0, y0, x1, y1, fn) in metadata.items()}


# ---------- VISUAL DEBUG ----------

def plot(pdf_path, metadata):
    pdf = pdfquery.PDFQuery(pdf_path)
    pdf.load(0)
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)
    pix = page.get_pixmap()
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    fig, ax = plt.subplots(1)
    ax.imshow(img[::-1, :, :], alpha=0.5)
    for s, coord in metadata.items():
        x0, y0, x1, y1, fn = coord
        width = x1 - x0
        height = y1 - y0
        rect = patches.Rectangle(
            (x0, y0),
            width,
            height,
            linewidth=1,
            edgecolor='blue',
            facecolor='none',
            alpha=1
        )
        ax.add_patch(rect)
    plt.gca().invert_yaxis()
    plt.show()


if __name__ == "__main__":
    pprint(parse(PDF_PATH, metadata_T1R)) 
    plot(PDF_PATH, metadata_T1R)

