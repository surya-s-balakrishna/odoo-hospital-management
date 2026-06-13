from odoo import models
class PatientCardXls(models.AbstractModel):
    _name = 'report.ez_hms.report_patient_card_xls'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, patient):
        sheet = workbook.add_worksheet('Patient Details')
        bold = workbook.add_format({'bold': True})
        date_style = workbook.add_format({'text_wrap': False,'num_format': 'dd-mm-yyyy'})
        row =2
        col=1
        sheet.write(1, 1, 'Name', bold)
        sheet.write(1, 2, 'Address', bold)
        sheet.write(1, 3, 'Date', bold)

        for obj in patient:
            row+=1

            sheet.write(row, col, obj.patient_id.name, bold)
            sheet.write(row, col+1, obj.home_address, bold)
            sheet.write(row, col+2, obj.date,date_style)

