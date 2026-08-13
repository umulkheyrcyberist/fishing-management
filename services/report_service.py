import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


class ReportService:

    @staticmethod
    def generate_pdf_invoice(filepath, invoice_title, header_data, table_headers, table_rows, summary_data):
        doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'InvoiceTitle',
            parent=styles['Heading1'],
            fontSize=22,
            textColor=colors.HexColor('#0F172A'),
            spaceAfter=12
        )
        
        elements.append(Paragraph(invoice_title, title_style))
        elements.append(Paragraph("<b>INAMACALIN FISHING MANAGEMENT SYSTEM</b>", styles['Normal']))
        elements.append(Spacer(1, 12))

        # Header Details Table
        header_table_data = [[f"<b>{k}:</b>", str(v)] for k, v in header_data.items()]
        t_header = Table(header_table_data, colWidths=[120, 380])
        t_header.setStyle(TableStyle([
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1E293B')),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_header)
        elements.append(Spacer(1, 18))

        # Line Items Table
        grid_data = [table_headers] + table_rows
        t_grid = Table(grid_data, colWidths=[120, 80, 80, 110, 110])
        t_grid.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ]))
        elements.append(t_grid)
        elements.append(Spacer(1, 18))

        # Summary Table
        summary_table_data = [[f"<b>{k}:</b>", str(v)] for k, v in summary_data.items()]
        t_summary = Table(summary_table_data, colWidths=[350, 150])
        t_summary.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#0F172A')),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_summary)

        doc.build(elements)
        return filepath