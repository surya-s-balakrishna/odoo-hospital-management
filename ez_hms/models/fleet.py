from odoo import api, fields, models, _
from datetime import date

from datetime import datetime

from dateutil.relativedelta import relativedelta


class FleetDriver(models.Model):
    _inherit = 'fleet.vehicle'

    date_of_birth = fields.Date(string="DOB")
    age = fields.Integer(string="Age")

    @api.onchange('date_of_birth')
    def _onchange_birth_date(self):
        if self.date_of_birth:
            d1 = datetime.strptime(str(self.date_of_birth), "%Y-%m-%d").date()

            d2 = date.today()

            self.age = relativedelta(d2, d1).years





