from odoo import fields, models


class DoctorDetails(models.Model):

    _name = "doctor.details"
    _description = "Doctor Details"
    _rec_name = "doctor"

    doctor = fields.Char(string='Doctor Name', required=True)
    department_name_id = fields.Many2one('hospital.department', string="Department", required=True)
    currency_id=fields.Many2one('res.currency',string="currency")
    fees=fields.Monetary(string="Fees")
    doct_from = fields.Datetime("From")
    doct_to= fields.Datetime("To")
    appoint_count = fields.Integer(compute='_compute_count')

    def _compute_count(self):

        for record in self:
            record.appoint_count = self.env['consultancy.details'].search_count(
                [('doctor_id', '=', self.id)])

    def action_consultation(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consultation',
            'res_model': 'consultancy.details',
            'domain': [('doctor_id', '=', self.id)],
            'view_mode': 'tree,form',
            'target': 'current',
        }

