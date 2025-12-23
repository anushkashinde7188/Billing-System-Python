from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from typing import Dict, List
import os

def create_bill_pdf(bill_data: Dict, filename: str) -> str:
    try:
        # Ensure the bills directory exists
        os.makedirs('bills', exist_ok=True)
        filepath = os.path.join('bills', filename)
        
        # Create the PDF document
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Add title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30
        )
        elements.append(Paragraph("Retail Store Bill", title_style))
        elements.append(Spacer(1, 12))
        
        # Add bill details
        bill_info = [
            ["Bill No:", bill_data['bill_no']],
            ["Date:", bill_data['date']],
            ["Customer Name:", bill_data['customer_name']],
            ["Phone:", bill_data['phone']]
        ]
        
        t = Table(bill_info, colWidths=[2*inch, 4*inch])
        t.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 20))
        
        # Add items table
        items_data = [["Item", "Quantity", "Price"]]
        for item in bill_data['items']:
            items_data.append([item['product'], str(item['qty']), f"₹{item['price']}"])
            
        t = Table(items_data, colWidths=[3*inch, 2*inch, 2*inch])
        t.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(t)
        elements.append(Spacer(1, 20))
        
        # Add totals
        totals_data = [
            ["Total Price:", f"₹{bill_data['total']}"],
            ["Tax (5%):", f"₹{bill_data['tax']}"],
            ["Grand Total:", f"₹{bill_data['grand_total']}"],
        ]
        
        t = Table(totals_data, colWidths=[3*inch, 2*inch])
        t.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('ALIGN', (-1, 0), (-1, -1), 'RIGHT'),
        ]))
        elements.append(t)
        
        # Build the PDF
        doc.build(elements)
        return filepath
        
    except Exception as e:
        print(f"Error creating PDF: {e}")
        return "" 