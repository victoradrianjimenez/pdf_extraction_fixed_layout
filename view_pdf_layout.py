import pdfquery
import fitz
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np


PDF_PATH = "./test.pdf"
PAGE_NUMBER = 0
MIN_WIDTH = MIN_HEIGHT = 3
MAX_WIDTH = MAX_HEIGHT = 500
LINE_WIDTH = 1
COLORS = {
    "LTRect": "red",
    "LTImage": "green",
    "LTCurve": "blue",
    "LTTextBoxHorizontal": "cyan",
    "LTTextLineHorizontal": "magenta"
}


def load_pdf_image(path, page_number):
    doc = fitz.open(path)
    page = doc.load_page(page_number)
    pix = page.get_pixmap()
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
        pix.height, pix.width, pix.n
    )
    return img
   

def extract_elements(pdf, page_number, tag):
    valid_box = lambda: (
        (MIN_HEIGHT <= float(this.get('height',0)) <= MAX_HEIGHT) and 
        (MIN_WIDTH <= float(this.get('width',0)) <= MAX_WIDTH)
    )
    data = pdf.pq(f'LTPage[page_index="{page_number}"] {tag}').filter(valid_box)
    return data


def draw_elements(ax, pdf, page_number):
    rectangles = []
    for tag, color in COLORS.items():
        elements = extract_elements(pdf, page_number, tag)
        for e in elements:
            x0 = float(e.attrib["x0"])
            y0 = float(e.attrib["y0"])
            x1 = float(e.attrib["x1"])
            y1 = float(e.attrib["y1"])
            rect = patches.Rectangle(
                (x0, y0),
                x1 - x0,
                y1 - y0,
                linewidth=LINE_WIDTH,
                edgecolor=color,
                facecolor='none',
                alpha=1
            )
            ax.add_patch(rect)
            rectangles.append((rect, e))
    return rectangles


def onclick(event, rectangles):
    if event.xdata is None or event.ydata is None:
        return
    print("")
    for rect, data in rectangles:
        x, y = rect.get_xy()
        w = abs(rect.get_width())
        h = abs(rect.get_height())
        if x <= event.xdata <= x + w and y <= event.ydata <= y + h:
            print(data.layout)


def add_legend(ax):
    handles=[
        patches.Patch(edgecolor=v, facecolor=v, label=k) 
        for k, v in COLORS.items()
    ]
    ax.legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(1.02, 0.5),
        borderaxespad=0
    )


def main():
    fig, ax = plt.subplots(1)
    
    img = load_pdf_image(PDF_PATH, PAGE_NUMBER)   
    ax.imshow(img[::-1, :, :], alpha=0.5)

    pdf = pdfquery.PDFQuery(PDF_PATH)
    pdf.load()
    rectangles = draw_elements(ax, pdf, PAGE_NUMBER)

    fig.canvas.mpl_connect(
        'button_press_event', 
        lambda event: onclick(event, rectangles)
    )
    plt.gca().invert_yaxis()
    add_legend(ax)
    plt.show()


if __name__ == "__main__":
    main()

