from odoo import api, fields, models,_



class BillSection(models.Model):
    _name = "bill.section"
    _description = "Bill Section"
    billing_id=fields.Char(string='Billing Id', required=True, copy=False, readonly=True,
                             default=lambda self: _('New'))
    patient_id = fields.Many2one('patient.details', string="Name")
    billing_date=fields.Date("Invoice Date", default=lambda self: fields.Date.today())

    @api.model
    def create(self, vals):
        if vals.get('billing_id', _('New')) == _('New'):
            vals['billing_id'] = self.env['ir.sequence'].next_by_code('billing.id') or _('New')
        res = super(BillSection, self).create(vals)
        return res


    def action_invoice(self):
       patient_calculation=self.env['consultancy.details'].search([('patient_id','=',self.patient_id.id)])
       medicine1=patient_calculation.medicine_total
       patient_calculation.medicine_fields_ids.flag=True
       # room_charge=patient_calculation.room_total


       invoice = self.env['account.move'].create({
               'move_type': 'out_invoice',


               'state': 'draft',
               'invoice_date': fields.Date.context_today(self),
               'invoice_line_ids': [(0, None, {

                   'product_id': self.env.ref('hospital_room_management.product_product_medicine_id').id,
                   'price_unit': medicine1,
               }),
       #                              (0, None, {
       #
       #                                  'product_id': self.env.ref('hospital_room_management.product_product_room_id').id,
       #                                  'price_unit': room_charge,
       #                              }),
       # #
       #                              (0, None, {
       #
       #                                  'product_id': product_name,
       #                                  'price_unit': product_cost,
       #                              })
                                    ]
           })
       #




