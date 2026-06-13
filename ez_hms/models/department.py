from odoo import fields, models


class DepartmentDetails(models.Model):

    _name = "hospital.department"
    _description = "Department Details"
    _rec_name = 'department'

    department = fields.Char(string='Department Name', required=True)
    days = fields.Integer("Notification Days")

