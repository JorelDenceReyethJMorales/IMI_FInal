"""
ISO/IEC 17025:2017 Compliant Export Services for Calibration Reports
Updated to match IMI Calibration Datasheet format
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from app.models.calibration import CalibrationReport, PassFail
from datetime import datetime
import io


def format_date_text(date_string: str) -> str:
    """
    Convert ISO date string to text-based format: DD-MMM-YYYY (e.g., 28-Dec-2025)
    """
    if not date_string:
        return "N/A"

    try:
        # Parse ISO format date string (handles both with and without time)
        if 'T' in date_string:
            # ISO format with time: 2025-12-28T20:30:45.123456
            dt = datetime.fromisoformat(date_string.split('T')[0])
        else:
            # Just date: 2025-12-28
            dt = datetime.fromisoformat(date_string)

        # Format as text-based: 28-Dec-2025
        return dt.strftime("%d-%b-%Y")
    except (ValueError, AttributeError):
        # If parsing fails, return the original string
        return str(date_string)


class ISO17025ExcelExportService:
    """ISO/IEC 17025:2017 compliant Excel export service - IMI Datasheet Style"""

    # IMI Calibration Datasheet color scheme
    HEADER_FILL = PatternFill(start_color="BFBFBF",
                              end_color="BFBFBF", fill_type="solid")
    HEADER_FONT = Font(bold=True, color="000000", size=10)
    LABEL_FILL = PatternFill()
    LABEL_FONT = Font(bold=False, color="000000", size=10)
    DATA_FILL = PatternFill(start_color="FFFFFF",
                            end_color="FFFFFF", fill_type="solid")
    DATA_FONT = Font(bold=False, color="000000", size=10)
    FAIL_FILL = PatternFill(start_color="FFFF00",
                            end_color="FFFF00", fill_type="solid")
    FAIL_FONT = Font(color="000000", bold=True, size=10)

    BORDER = Border(
        left=Side(style='thin', color='000000'),
        right=Side(style='thin', color='000000'),
        top=Side(style='thin', color='000000'),
        bottom=Side(style='thin', color='000000')
    )

    @staticmethod
    def export_to_excel(report: CalibrationReport) -> bytes:
        """
        Export calibration report to ISO/IEC 17025:2017 compliant Excel format
        matching IMI Calibration Datasheet style
        """
        if not report or not report.test_points:
            raise ValueError("Report is missing or has no test points")

        wb = Workbook()
        ws = wb.active
        ws.title = "Calibration Datasheet"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4

        current_row = 1

        # ===== HEADER SECTION =====
        # Company Information (Right side in original)

        # Title
        ws.merge_cells(f'A{current_row}:G{current_row}')
        title_cell = ws[f'A{current_row}']
        title_cell.value = "CALIBRATION DATASHEET"
        title_cell.font = Font(bold=True, size=14)
        title_cell.alignment = Alignment(horizontal='left', vertical='center')
        current_row += 1

        # Certificate No. and Job REF No.
        ws[f'A{current_row}'] = "Certificate No.:"
        ws[f'B{current_row}'] = report.report_id
        ws[f'E{current_row}'] = "Job REF No.:"
        ws[f'F{current_row}'] = report.report_id
        for col in ['A', 'E']:
            ws[f'{col}{current_row}'].font = Font(bold=False, size=9)
        current_row += 1

        # Metcal ID Number and Date
        ws[f'A{current_row}'] = "Metcal ID Number:"
        ws[f'B{current_row}'] = report.dut_asset_id or "N/A"
        ws.merge_cells(f'E{current_row}:F{current_row}')
        ws[f'E{current_row}'] = format_date_text(report.created_at)
        ws[f'A{current_row}'].font = Font(bold=False, size=9)
        current_row += 2

        # ===== UNIT UNDER TEST SECTION =====
        ws.merge_cells(f'A{current_row}:G{current_row}')
        section_cell = ws[f'A{current_row}']
        section_cell.value = "Unit Under Test"
        section_cell.fill = ISO17025ExcelExportService.LABEL_FILL
        section_cell.font = Font(bold=True, size=10)
        section_cell.alignment = Alignment(
            horizontal='left', vertical='center')
        section_cell.border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Item Name and Capacity/Range
        ws[f'A{current_row}'] = "Item Name:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:C{current_row}')
        ws[f'B{current_row}'] = report.dut_model
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'E{current_row}'] = "Capacity/Range:"
        ws[f'E{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'E{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'F{current_row}:G{current_row}')
        ws[f'F{current_row}'] = report.test_type
        ws[f'F{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Graduation/Increment and Manufacturer
        ws[f'A{current_row}'] = "Graduation/Increment:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:C{current_row}')
        ws[f'B{current_row}'] = "1/2"
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'E{current_row}'] = "Manufacturer/Brand and Model:"
        ws[f'E{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'E{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'F{current_row}:G{current_row}')
        ws[f'F{current_row}'] = report.dut_model
        ws[f'F{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Serial No. and Previous REF
        ws[f'A{current_row}'] = "Serial No.:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:C{current_row}')
        ws[f'B{current_row}'] = report.dut_serial
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'E{current_row}'] = "REF No.:"
        ws[f'E{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'E{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'F{current_row}:G{current_row}')
        ws[f'F{current_row}'] = "RECALL"
        ws[f'F{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Calibrated By and Dates
        ws[f'A{current_row}'] = "Calibrated By:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:C{current_row}')
        ws[f'B{current_row}'] = report.operator
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'E{current_row}'] = "Date Calibrated:"
        ws[f'E{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'E{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws[f'F{current_row}'] = format_date_text(report.created_at)
        ws[f'F{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'G{current_row}'] = "Due Date:"
        ws[f'G{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'G{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 2

        # ===== REFERENCE DATA SECTION =====
        ws.merge_cells(f'A{current_row}:G{current_row}')
        section_cell = ws[f'A{current_row}']
        section_cell.value = "Reference Data"
        section_cell.fill = ISO17025ExcelExportService.LABEL_FILL
        section_cell.font = Font(bold=True, size=10)
        section_cell.alignment = Alignment(
            horizontal='left', vertical='center')
        section_cell.border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Used Standard/Control
        ws[f'A{current_row}'] = "Used Standard/Control#:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:C{current_row}')
        ws[f'B{current_row}'] = report.calibrator_model
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER

        ws[f'E{current_row}'] = "Endorsed by:"
        ws[f'E{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'E{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'F{current_row}:G{current_row}')
        ws[f'F{current_row}'] = report.operator
        ws[f'F{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Return Address
        ws[f'A{current_row}'] = "Return Address:"
        ws[f'A{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
        ws[f'A{current_row}'].border = ISO17025ExcelExportService.BORDER
        ws.merge_cells(f'B{current_row}:G{current_row}')
        ws[f'B{current_row}'] = "ATC LABORATORY - RELIABILITY"
        ws[f'B{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 2

        # ===== ENVIRONMENTAL CONDITIONS SECTION =====
        ws.merge_cells(f'A{current_row}:G{current_row}')
        section_cell = ws[f'A{current_row}']
        section_cell.value = "Environmental Condition"
        section_cell.fill = ISO17025ExcelExportService.LABEL_FILL
        section_cell.font = Font(bold=True, size=10)
        section_cell.alignment = Alignment(
            horizontal='left', vertical='center')
        section_cell.border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Environmental data headers
        ws[f'A{current_row}'] = ""
        ws[f'B{current_row}'] = "°C"
        ws[f'C{current_row}'] = "Relative Humidity"
        ws[f'D{current_row}'] = "Location"
        for col in ['A', 'B', 'C', 'D']:
            ws[f'{col}{current_row}'].fill = ISO17025ExcelExportService.LABEL_FILL
            ws[f'{col}{current_row}'].border = ISO17025ExcelExportService.BORDER
            ws[f'{col}{current_row}'].font = Font(bold=False, size=9)
        current_row += 1

        # START conditions
        ws[f'A{current_row}'] = "START:"
        ws[f'B{current_row}'] = str(
            report.temperature_c) if report.temperature_c else "23.6"
        ws[f'C{current_row}'] = f"{report.humidity_percent} %RH" if report.humidity_percent else "62.0 %RH"
        ws.merge_cells(f'D{current_row}:G{current_row}')
        ws[f'D{current_row}'] = "Central Calibration Electrical Room"
        for col in ['A', 'B', 'C', 'D']:
            ws[f'{col}{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # END conditions
        ws[f'A{current_row}'] = "END:"
        ws[f'B{current_row}'] = str(
            report.temperature_c) if report.temperature_c else "23.2"
        ws[f'C{current_row}'] = f"{report.humidity_percent} %RH" if report.humidity_percent else "58.0 %RH"
        ws[f'D{current_row}'] = "On-Site, etc."
        for col in ['A', 'B', 'C', 'D']:
            ws[f'{col}{current_row}'].border = ISO17025ExcelExportService.BORDER
        current_row += 2

        # ===== TEST RESULTS TABLE =====
        ws.merge_cells(f'A{current_row}:L{current_row}')
        section_cell = ws[f'A{current_row}']
        section_cell.value = f"{report.test_type} - Measurement Accuracy Test"
        section_cell.fill = ISO17025ExcelExportService.LABEL_FILL
        section_cell.font = Font(bold=True, size=10)
        section_cell.alignment = Alignment(
            horizontal='center', vertical='center')
        section_cell.border = ISO17025ExcelExportService.BORDER
        current_row += 1

        # Table Headers matching IMI format - Two row structure
        header_row_1 = current_row

        # First header row with merged cells for LIMIT READING
        ws[f'A{header_row_1}'] = "INSTRUMENT\n RANGE"
        ws[f'B{header_row_1}'] = "APPLIED VALUE"
        ws.merge_cells(f'C{header_row_1}:E{header_row_1}')
        ws[f'C{header_row_1}'] = "LIMIT READING"
        ws[f'F{header_row_1}'] = "STANDARD\nUNCERTAINTY"
        ws[f'G{header_row_1}'] = "Mean"

        # Style first header row
        for col in ['A', 'B', 'C', 'F', 'G']:
            ws[f'{col}{header_row_1}'].fill = ISO17025ExcelExportService.HEADER_FILL
            ws[f'{col}{header_row_1}'].font = ISO17025ExcelExportService.HEADER_FONT
            ws[f'{col}{header_row_1}'].alignment = Alignment(
                horizontal='center', vertical='center', wrap_text=True)
            ws[f'{col}{header_row_1}'].border = ISO17025ExcelExportService.BORDER

        ws.row_dimensions[header_row_1].height = 25
        current_row += 1

        # Second header row (TRIAL 1, TRIAL 2, TRIAL 3)
        header_row_2 = current_row

        ws[f'A{header_row_2}'] = ""
        ws[f'B{header_row_2}'] = ""
        ws[f'C{header_row_2}'] = "TRIAL 1"
        ws[f'D{header_row_2}'] = "TRIAL 2"
        ws[f'E{header_row_2}'] = "TRIAL 3"
        ws[f'F{header_row_2}'] = ""
        ws[f'G{header_row_2}'] = ""

        # Style second header row
        for col in ['A', 'B', 'C', 'D', 'E', 'F', 'G']:
            ws[f'{col}{header_row_2}'].fill = ISO17025ExcelExportService.HEADER_FILL
            ws[f'{col}{header_row_2}'].font = ISO17025ExcelExportService.HEADER_FONT
            ws[f'{col}{header_row_2}'].alignment = Alignment(
                horizontal='center', vertical='center', wrap_text=True)
            ws[f'{col}{header_row_2}'].border = ISO17025ExcelExportService.BORDER

        ws.row_dimensions[header_row_2].height = 20
        current_row += 1

        # Add test points data
        for idx, point in enumerate(report.test_points, 1):
            # Get individual readings (trials) - safely handle missing readings
            readings = point.readings if point.readings else []
            trial_1 = f"{readings[0]:.6f} mV" if len(readings) > 0 else "N/A"
            trial_2 = f"{readings[1]:.6f} mV" if len(readings) > 1 else "N/A"
            trial_3 = f"{readings[2]:.6f} mV" if len(readings) > 2 else "N/A"

            # Safely format values with defaults
            calibrator_output = point.calibrator_output if hasattr(
                point, 'calibrator_output') and point.calibrator_output is not None else 0.0
            combined_uncertainty = point.combined_uncertainty if hasattr(
                point, 'combined_uncertainty') and point.combined_uncertainty is not None else 0.0
            mean_reading = point.mean_reading if hasattr(
                point, 'mean_reading') and point.mean_reading is not None else 0.0

            row_data = [
                "",  # Instrument column
                f"{calibrator_output:.6f} mV",
                trial_1,
                trial_2,
                trial_3,
                f"{combined_uncertainty:.6f}",
                f"{mean_reading:.6f}",
            ]

            for col_idx, value in enumerate(row_data, 1):
                col_letter = get_column_letter(col_idx)
                cell = ws[f'{col_letter}{current_row}']
                cell.value = value
                cell.border = ISO17025ExcelExportService.BORDER
                cell.alignment = Alignment(
                    horizontal='center', vertical='center')

                # Apply yellow fill for failed points
                if point.pass_fail == PassFail.FAIL:
                    cell.fill = ISO17025ExcelExportService.FAIL_FILL
                    cell.font = ISO17025ExcelExportService.FAIL_FONT
                else:
                    cell.fill = ISO17025ExcelExportService.DATA_FILL
                    cell.font = ISO17025ExcelExportService.DATA_FONT

            current_row += 1

        # Set column widths
        ws.column_dimensions['A'].width = 18
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 18
        ws.column_dimensions['G'].width = 12

        # Save to bytes
        file_bytes = io.BytesIO()
        wb.save(file_bytes)
        file_bytes.seek(0)
        return file_bytes.getvalue()


class ISO17025PDFExportService:
    """ISO/IEC 17025:2017 compliant PDF export service - IMI Style"""

    @staticmethod
    def export_to_pdf(report: CalibrationReport) -> bytes:
        """
        Export calibration report to ISO/IEC 17025:2017 compliant PDF format
        matching IMI Calibration Datasheet style
        """
        if not report or not report.test_points:
            raise ValueError("Report is missing or has no test points")

        file_bytes = io.BytesIO()
        doc = SimpleDocTemplate(
            file_bytes,
            pagesize=A4,
            rightMargin=12*mm,
            leftMargin=12*mm,
            topMargin=15*mm,
            bottomMargin=15*mm,
            title=f"Calibration Datasheet {report.report_id}"
        )

        styles = getSampleStyleSheet()
        story = []

        # Company header
        company_style = ParagraphStyle(
            'CompanyHeader',
            parent=styles['Normal'],
            fontSize=11,
            alignment=1,  # Center
            spaceAfter=3,
        )

      
        # Title
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=14,
            textColor=colors.black,
            spaceAfter=8,
        )
        story.append(Paragraph("CALIBRATION DATASHEET", title_style))
        story.append(Spacer(1, 0.1*inch))

        # Certificate info
        cert_data = [
            ["Certificate No.:", report.report_id,
                "", "Job REF No.:", report.report_id],
            ["Metcal ID Number:", report.dut_asset_id or "N/A",
                "", "", format_date_text(report.created_at)],
        ]
        cert_table = Table(cert_data, colWidths=[
                           1.2*inch, 1.8*inch, 0.3*inch, 1.2*inch, 1.8*inch])
        cert_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]))
        story.append(cert_table)
        story.append(Spacer(1, 0.15*inch))

        # Section header style
        section_style = ParagraphStyle(
            'SectionStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            leftIndent=3,
            spaceAfter=3,
        )

        # Unit Under Test
        story.append(Paragraph("<b>Unit Under Test</b>", section_style))

        uut_data = [
            ["Item Name:", report.dut_model, "Capacity/Range:", report.test_type],
            ["Graduation/Increment:", "1/2",
                "Manufacturer/Brand and Model:", report.dut_model],
            ["Serial No.:", report.dut_serial,
                "REF No.:", "RECALL"],
            ["Calibrated By:", report.operator,
                "Date Calibrated:", format_date_text(report.created_at)],
        ]

        uut_table = Table(uut_data, colWidths=[
                          1.5*inch, 2*inch, 2*inch, 2*inch])
        uut_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#BFBFBF')),
            ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#BFBFBF')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(uut_table)
        story.append(Spacer(1, 0.15*inch))

        # Reference Data
        story.append(Paragraph("<b>Reference Data</b>", section_style))

        ref_data = [
            ["Used Standard/Control#:", report.calibrator_model,
                "Endorsed by:", report.operator],
            ["Return Address:", "ATC LABORATORY - RELIABILITY", "", ""],
        ]

        ref_table = Table(ref_data, colWidths=[
                          1.5*inch, 2*inch, 1.5*inch, 2.5*inch])
        ref_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#BFBFBF')),
            ('BACKGROUND', (2, 0), (2, 0), colors.HexColor('#BFBFBF')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (1, 1), (3, 1)),
        ]))
        story.append(ref_table)
        story.append(Spacer(1, 0.15*inch))

        # Environmental Conditions
        story.append(
            Paragraph("<b>Environmental Condition</b>", section_style))

        env_data = [
            ["", "°C", "Relative Humidity", "Location"],
            ["START:", str(report.temperature_c) if report.temperature_c else "23.6",
             f"{report.humidity_percent} %RH" if report.humidity_percent else "62.0 %RH",
             "Central Calibration Electrical Room"],
            ["END:", str(report.temperature_c) if report.temperature_c else "23.2",
             f"{report.humidity_percent} %RH" if report.humidity_percent else "58.0 %RH",
             "On-Site, etc."],
        ]

        env_table = Table(env_data, colWidths=[
                          0.8*inch, 0.8*inch, 1.5*inch, 4.4*inch])
        env_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#BFBFBF')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (3, 0), (3, -1), 'LEFT'),
        ]))
        story.append(env_table)
        story.append(Spacer(1, 0.2*inch))

        # Test Results
        story.append(Paragraph(
            f"<b>{report.test_type} - Measurement Accuracy Test</b>", section_style))

        # Create two-row header structure with merged cells
        measurement_data = []

        # Note: In ReportLab PDF, we'll simulate the merged cell appearance with spanning

        # Header row 1
        measurement_data.append(["INSTRUMENT\nINT PART", "APPLIED VALUE",
                                "LIMIT READING", "", "", "STANDARD\nUNCERTAINTY", "Mean"])
        # Header row 2
        measurement_data.append(
            ["", "", "TRIAL 1", "TRIAL 2", "TRIAL 3", "", ""])

        for idx, point in enumerate(report.test_points, 1):
            # Safely handle readings
            readings = point.readings if point.readings else []
            trial_1 = f"{readings[0]:.4f}" if len(readings) > 0 else "N/A"
            trial_2 = f"{readings[1]:.4f}" if len(readings) > 1 else "N/A"
            trial_3 = f"{readings[2]:.4f}" if len(readings) > 2 else "N/A"

            # Safely format values with defaults
            calibrator_output = point.calibrator_output if hasattr(
                point, 'calibrator_output') and point.calibrator_output is not None else 0.0
            combined_uncertainty = point.combined_uncertainty if hasattr(
                point, 'combined_uncertainty') and point.combined_uncertainty is not None else 0.0
            mean_reading = point.mean_reading if hasattr(
                point, 'mean_reading') and point.mean_reading is not None else 0.0

            row = [
                "",
                f"{calibrator_output:.4f} mV",
                f"{trial_1} mV",
                f"{trial_2} mV",
                f"{trial_3} mV",
                f"{combined_uncertainty:.6f}",
                f"{mean_reading:.4f}",
            ]
            measurement_data.append(row)

        measurement_table = Table(measurement_data, colWidths=[
                                  1*inch, 1*inch, 0.8*inch, 0.8*inch, 0.8*inch, 1.2*inch, 1*inch])

        table_style = [
            ('BACKGROUND', (0, 0), (-1, 1), colors.HexColor('#BFBFBF')),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            # Span LIMIT READING across three trial columns in first header row
            ('SPAN', (2, 0), (4, 0)),
        ]

        # Highlight failed rows with yellow (offset by 2 for header rows)
        for row_idx, point in enumerate(report.test_points, 2):
            if point.pass_fail == PassFail.FAIL:
                table_style.append(
                    ('BACKGROUND', (0, row_idx), (-1, row_idx), colors.HexColor('#FFFF00')))

        measurement_table.setStyle(TableStyle(table_style))
        story.append(measurement_table)

        # Build PDF
        doc.build(story)
        file_bytes.seek(0)
        return file_bytes.getvalue()
