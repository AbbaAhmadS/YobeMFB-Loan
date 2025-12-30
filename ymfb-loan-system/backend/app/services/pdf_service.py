"""
PDF generation service for loan applications
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import qrcode
from io import BytesIO
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.models.loan_application import LoanApplication


def generate_qr_code(data: str) -> BytesIO:
    """Generate QR code image"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


def generate_loan_application_pdf(application: LoanApplication, output_path: str) -> str:
    """Generate PDF for loan application"""
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Add title
    story.append(Paragraph("YOBE MICROFINANCE BANK", title_style))
    story.append(Paragraph("LOAN APPLICATION FORM", title_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Add passport photo and QR code side by side
    if application.passport_photo:
        photo_path = Path(settings.UPLOAD_DIR) / application.passport_photo
        if photo_path.exists():
            img = Image(str(photo_path), width=1.5*inch, height=1.5*inch)
            
            # Generate QR code
            qr_data = f"Application Number: {application.application_number}"
            qr_buffer = generate_qr_code(qr_data)
            qr_img = Image(qr_buffer, width=1*inch, height=1*inch)
            
            # Create table for photo and QR code
            photo_table = Table([[img, qr_img]], colWidths=[2*inch, 2*inch])
            photo_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(photo_table)
            story.append(Spacer(1, 0.2*inch))
    
    # Personal Information Section
    story.append(Paragraph("<b>PERSONAL INFORMATION</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    personal_data = [
        ['Application Number:', application.application_number],
        ['Full Name:', application.name],
        ['Phone:', application.phone],
        ['BVN:', application.bvn],
        ['NIN:', application.nin],
        ['Address:', application.address],
    ]
    
    if application.ministry:
        personal_data.append(['Ministry:', application.ministry])
    if application.employee_id:
        personal_data.append(['Employee ID:', application.employee_id])
    
    personal_table = Table(personal_data, colWidths=[2.5*inch, 4*inch])
    personal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(personal_table)
    story.append(Spacer(1, 0.2*inch))
    
    # Loan Details Section
    story.append(Paragraph("<b>LOAN DETAILS</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    loan_data = [
        ['Loan Amount:', f'₦{application.amount:,.2f}'],
        ['Loan Period:', f'{application.period} months'],
        ['Loan Purpose:', application.purpose.value.title()],
    ]
    
    if application.months_to_deduct:
        loan_data.append(['Months to Deduct:', application.months_to_deduct])
    if application.interest_rate:
        loan_data.append(['Interest Rate:', f'{application.interest_rate}%'])
    if application.approved_amount:
        loan_data.append(['Approved Amount:', f'₦{application.approved_amount:,.2f}'])
    
    loan_table = Table(loan_data, colWidths=[2.5*inch, 4*inch])
    loan_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(loan_table)
    story.append(Spacer(1, 0.2*inch))
    
    # Bank Details Section
    if application.ymfb_account_number or application.other_bank_account:
        story.append(Paragraph("<b>BANK DETAILS</b>", styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        bank_data = []
        if application.ymfb_account_number:
            bank_data.append(['YMFB Account Number:', application.ymfb_account_number])
        if application.other_bank_account:
            bank_data.append(['Other Bank Account:', application.other_bank_account])
        if application.account_type:
            bank_data.append(['Account Type:', application.account_type.value.title()])
        if application.account_balance:
            bank_data.append(['Account Balance:', f'₦{application.account_balance:,.2f}'])
        
        bank_table = Table(bank_data, colWidths=[2.5*inch, 4*inch])
        bank_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(bank_table)
        story.append(Spacer(1, 0.2*inch))
    
    # Status Section
    story.append(Paragraph("<b>APPLICATION STATUS</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    status_data = [
        ['Status:', application.status.value.replace('_', ' ').title()],
        ['Payment Status:', application.payment_status.value.title()],
    ]
    
    if application.submitted_at:
        story.append(Paragraph(f"Submitted: {application.submitted_at.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    
    status_table = Table(status_data, colWidths=[2.5*inch, 4*inch])
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (1, 0), (1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(status_table)
    
    # Build PDF
    doc.build(story)
    return output_path

