from odoo import api, fields, models,_
from odoo.exceptions import ValidationError
import re
from datetime import date, timedelta


class PatientDetails(models.Model):
    _name = "patient.details"
    _description = "Patient Details"

    patient_id = fields.Char(string='Patient Id', required=True, copy=False, readonly=True,
                             default=lambda self: _('New'))
    name = fields.Char(string='Name', required=True)
    address = fields.Text(string='Address')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ], required=True, default='male')

    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Phone')
    patient_image=fields.Binary(string='patient')
    appoint_count = fields.Integer(compute='_compute_count')
    user_id = fields.Many2one('res.users', string="User", default=lambda self: self.env.user.id)

    def _compute_count(self):

        for record in self:
            record.appoint_count = self.env['booking.details'].search_count(
                [('patient_name_id', '=', self.id)])

    @api.constrains('phone')
    def validate_phone(self):
        for obj in self:
            if len(str(obj.phone)) != 10:
                raise ValidationError("Please Provide valid phone-number: %s" % obj.phone)
            elif not str(obj.phone).isdigit():
                raise ValidationError("Please Provide valid phone-number: %s" % obj.phone)
            return True

    @api.constrains('email')
    def validate_email(self):
        regex = '^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'
        for obj in self:
            if re.search(regex, obj.email) == None:
                raise ValidationError("Please Provide valid Email Address: %s" % obj.email)
            return True

    @api.model
    def create(self, vals):
        if vals.get('patient_id', _('New')) == _('New'):
            vals['patient_id'] = self.env['ir.sequence'].next_by_code('patient.id') or _('New')
        res = super(PatientDetails, self).create(vals)
        return res

    def action_open_appointments(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Appointments',
            'res_model': 'booking.details',
            'domain': [('patient_name_id', '=', self.id)],

            'view_mode': 'tree,form',
            'target': 'current',
        }

    def name_get(self):
        result = []

        for rec in self:
            result.append((rec.id, '%s - %s' % (rec.patient_id, rec.name)))
        return result

    @ api.model
    def _name_search(self,name='', args=None, operator='ilike', limit=100):
        # args=args or []
        domain=[]
        if name:
            domain = ['|', ('name', operator, name), ('phone', operator, name)]
        return self._search(domain)








