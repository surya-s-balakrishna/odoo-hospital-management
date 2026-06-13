from odoo import api, fields, models


class ConsultancyDetails(models.Model):
    _name = 'consultancy.details'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    _description = "Consultancy Details"
    _rec_name = 'patient_id'

    patient_id = fields.Many2one( 'patient.details', string="Name")
    home_address = fields.Text(string='Address')
    doctor_id = fields.Many2one( 'doctor.details', string="Doctor")
    date=fields.Date(string='Date')

    patient_consult_ids = fields.One2many("consultancy.patients", 'consultation_id', string='consultancy')
    next_date = fields.Date(string='Next Consultation')
    total = fields.Float('Total Amount', compute='_get_total')
    state=fields.Selection([('new', 'New'), ('out', 'Out-Patient'),
                              ('in', 'Admitted'),('discharge','Discharged'), ('invoice','invoiced')], default='new',
                             string="Status", tracking=True)
    medicine_fields_ids = fields.One2many("medicine.details", 'patients_id', "Medicine")
    medicine_total = fields.Float('Total Amount', compute='_total')

    @api.depends('patient_consult_ids')
    def _get_total(self):
        for data in self:
            total_amount = 0

            total_amount += data.patient_consult_ids.fees
            self.total = total_amount


    def action_inpatient(self):
        self.state='in'

    def action_outpatient(self):
        self.state = 'out'

    def action_invoiced(self):

        medicine1 = self.medicine_total
        self.medicine_fields_ids.flag=True

        room_rent=self.env['patient.details'].search([('id','=',self.patient_id.id)])
        fee=room_rent.room_total
        room_rent. room_charge_ids.flag=True
        print(fee)


        invoice = self.env['account.move'].create({
            'partner_id': self.patient_id.id,
            'move_type': 'out_invoice',

            'state': 'draft',
            'invoice_date': fields.Date.context_today(self),
            'invoice_line_ids': [(0, None, {

                'product_id': self.env.ref('hospital_room_management.product_product_medicine_id').id,
                'price_unit': medicine1,
            }),
                                                              (0, None, {

                                                                  'product_id': self.env.ref('hospital_room_management.product_product_room_id').id,
                                                                  'price_unit': fee,
                                                              }),
                                 #
                                                              (0, None, {

                                                                  'product_id': self.patient_consult_ids.description_product_id,
                                                                  'price_unit': self.patient_consult_ids.fees,
                                                              })
                                 ]
        })

        self.state='invoice'


    @api.depends('medicine_fields_ids')
    def _total(self):
        for data in self:
            total_amount = 0
            for value in data.medicine_fields_ids:
                if value.flag == False:
                    total_amount += value.amount

            self.medicine_total = total_amount


class PatientConsultancy(models.Model):
    _name = 'consultancy.patients'
    _description = 'Consultation Patient'
    # _inherit = 'product.template'

    date_time = fields.Date("Date")
    # patient_description = fields.Text("Description")
    # description_id=fields.Many2one('product.template',string="Description")
    description_product_id = fields.Many2one('product.product', string="Description")

    consultation_id = fields.Many2one('consultancy.details', string='consultation')
    fees = fields.Integer(string="Fees")



    # @api.onchange('description_product_id')
    # def on_change_charge(self):
    #     self.fees=self.description_product_id.list_price

class MedicineDetails(models.Model):
    _name = "medicine.details"
    _description = "Medicine Details"

    medicine_name=fields.Many2one('product.product',"Medicine")
    amount=fields.Float(related='medicine_name.list_price',string="price")
    flag=fields.Boolean("flag")
    patients_id=fields.Many2one('consultancy.details')




















