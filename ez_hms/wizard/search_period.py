from odoo import api, fields, models


class SearchPeriodWizard(models.TransientModel):
    _name = "search.period.wizard"
    _description = "Search Period Wizard"

    from_time = fields.Date(string='From Date')
    to_time=fields.Date(string='To Date')

    def action_search_period(self):
        date_period = self.env['consultancy.details'].search([('date', '>=', self.from_time),('date', '<=', self.to_time)])
        print(date_period)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Consultation',
            'res_model': 'consultancy.details',
            'domain': [('date', '>=', self.from_time),('date', '<=', self.to_time)] ,

            'view_mode': 'tree,form',
            'target': 'current',
        }

    def action_search_print(self):

        data = {
            'model': 'consultancy.details',
            'form': self.read()[0]
            }
        domain = []
        if self.from_time:
            domain += [('date', '>=', self.from_time)]
        if self.to_time:
            domain += [('date', '<=', self.to_time)]
        appointments = self.env['consultancy.details'].search(domain)
        appoint_list = []
        for app in appointments:
            vals = {
                'id':app.id,
                'patient_name': app.patient_id.name,
                'address': app.home_address,
                'date': app.date
            }
            appoint_list.append(vals)
        data['appointments'] = appoint_list

        return self.env.ref('ez_hms.action_consultancy_period').report_action(self, data=data)
