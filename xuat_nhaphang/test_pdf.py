import io
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def test_pdf():
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if os.path.exists(font_path):
        try:
            pdfmetrics.registerFont(TTFont('Arial', font_path))
        except:
            pass

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CustomTitle', fontName='Arial', fontSize=16, alignment=1, spaceAfter=12))
    styles.add(ParagraphStyle(name='CustomNormal', fontName='Arial', fontSize=10, spaceAfter=6))
    
    elements = []
    elements.append(Paragraph("PHIẾU NHẬP KHO", styles['CustomTitle']))
    elements.append(Paragraph("Nhà cung cấp: Test", styles['CustomNormal']))
    elements.append(Spacer(1, 12))
    
    data = [["STT", "Tên sản phẩm", "Mã màu", "ĐVT", "Số lượng", "Đơn giá", "Thành tiền"]]
    data.append([1, "Sơn nội thất", "A01", "Lon 5L", 10, "100,000", "1,000,000"])
    
    t = Table(data, colWidths=[30, 150, 60, 80, 60, 70, 80])
    t.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Arial'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('ALIGN', (4,1), (-1,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.black),
        ('BOX', (0,0), (-1,-1), 0.25, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
    ]))
    
    elements.append(t)
    doc.build(elements)
    print("PDF built successfully")

test_pdf()
