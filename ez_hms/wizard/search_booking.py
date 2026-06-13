from odoo import api, fields, models, _


class SearchBookingWizard(models.TransientModel):
    _name = "search.booking.wizard"
    _description = "Search Booking Wizard"

    patient_name_id = fields.Many2one('patient.details', string='Patient Name')

    def action_search_booking(self):
        action = self.env.ref('ez_hms.action_consultancy_details').read()[0]
        # print("ppppppppppp", action)
        action['domain'] = [('patient_id', '=', self.patient_name_id.id)]
        return action
