from odoo import  api,fields, models, _
from odoo.exceptions import ValidationError
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
from datetime import timedelta, datetime
from dateutil.relativedelta import relativedelta
from datetime import date
# from datetime import timedelta


class BookingDetails(models.Model):

    _name = "booking.details"
    _inherit =['mail.thread', 'mail.activity.mixin']
    _description = "Booking Details"
    _rec_name = 'patient_name_id'

    booking_id = fields.Char(string='Booking Id', required=True, copy=False, readonly=True,
                             default=lambda self: _('New'))
    token_no = fields.Char(string='Token No')

    patient_name_id = fields.Many2one('patient.details', string="Name")
    date_of_birth = fields.Date(string="DOB")
    age = fields.Integer(string='Age', tracking=True)
    address = fields.Text(string='Address', help="permanent address")
    description = fields.Html('Description')
    date = fields.Date(string="Date")
    # end_date = fields.Date(string='end date')
    booking_time = fields.Datetime(string="Booking Time")
    attachment = fields.Binary(string="Attachment")
    existing_patient = fields.Boolean(string="Active",required=True)
    state = fields.Selection([('new', 'New'), ('confirm', 'Confirm'),
                              ('done', 'Done'),('cancel','Cancelled') ], default='new',
                             string="Status", tracking=True)
    # department_ids = fields.Many2many('hospital.department', 'department_employee_details_rel', 'booking_id',
    #                                                                   'patient_id', 'Department',copy=False)

    user_id = fields.Many2one('res.users', string="User", default=lambda self: self.env.user.id)
    hospital_ids = fields.One2many('hospital.booking', 'appoint_id',
                                   string="Appointment")
    total = fields.Float('Total Amount', compute='_get_sum_total')
    # token_no = fields.Char(string='Token No')
    token = fields.Integer('Token No')
    doct_id = fields.Many2one('doctor.details', string="Doctor",required=True)
    department_name_ids = fields.Many2one('hospital.department', string="Department",required=True)
    # department_name = fields.Char('Department')
    amount = fields.Float(string="Amount")
    end_date = fields.Date('End Date')

    @api.onchange('doct_id')
    def _onchange_doctor(self):
        self.amount = self.doct_id.fees
        self.department_name_ids=self.doct_id.department_name_id
    # _sql_constraints = [('token_unique','UNIQUE(token_no)',"The token number must be unique"),]

    @api.onchange('patient_name_id')
    def _onchange_patient(self):
        self.address = self.patient_name_id.address


    def action_confirm(self):
        date_list = [(0, 0, {
            'date_time': self.date,
            'fees': self.amount,
            'description_product_id':self.env.ref('ez_hms.product_product_service_id').id

        })]

        self.env['consultancy.details'].create(
            {
                'patient_id': self.patient_name_id.id,
                'home_address':self.address,
                'doctor_id':self.doct_id.id,

                'patient_consult_ids': date_list



            }
        )

        self.state = 'confirm'
        action = self.env.ref('ez_hms.action_consultancy_details').read()[0]
        print("ppppppppppp",action)
        action['domain'] = [('patient_id', '=', self.patient_name_id.id)]
        return action

    def action_cancel(self):
        self.state = 'cancel'

    def action_done(self):
        self.state = 'done'

    def unlink(self):
        if self.state == 'done':
            raise ValidationError("You cannot delete")
        return super(BookingDetails, self).unlink()

    @api.onchange('date')
    def onchange_end_date(self):
        if self.date:
            self.end_date = self.date + timedelta(days=30)

    @api.onchange('date_of_birth')
    def _onchange_birth_date(self):
        if self.date_of_birth:
            d1 = datetime.strptime(str(self.date_of_birth), "%Y-%m-%d").date()

            d2 = date.today()

            self.age = relativedelta(d2, d1).years

    @api.model
    def create(self, vals):
        if vals.get('booking_id', _('New')) == _('New'):
            vals['booking_id'] = self.env['ir.sequence'].next_by_code('booking.id') or _('New')
        res = super(BookingDetails, self).create(vals)
        return res

    @api.depends('amount')
    def _get_sum_total(self):
        for data in self:
            total_amount = 0

            total_amount += data.amount
            data.total = total_amount

    @api.constrains('hospital_ids')
    def get_two_time_comp(self):
        if self.hospital_ids:

            patint_from = fields.Datetime.context_timestamp(self, datetime.strptime(str(self.hospital_ids.appoint_from),
                                                                                    DEFAULT_SERVER_DATETIME_FORMAT))
            doctr_from = fields.Datetime.context_timestamp(self, datetime.strptime(str(self.doct_id.doct_from),
                                                                                   DEFAULT_SERVER_DATETIME_FORMAT))
            patint_to = fields.Datetime.context_timestamp(self, datetime.strptime(str(self.hospital_ids.appoint_to),
                                                                                 DEFAULT_SERVER_DATETIME_FORMAT))
            doctr_to = fields.Datetime.context_timestamp(self, datetime.strptime(str(self.doct_id.doct_to),
                                                                                 DEFAULT_SERVER_DATETIME_FORMAT))
            if patint_from >= doctr_from:

                if patint_to <= doctr_to:
                    return True
                else:
                    raise ValidationError("DOCTOR UNAVAILABLE")
            else:
                raise ValidationError("Doctor Unavailable")


    @api.model
    def default_get(self, fields_list):
        res = super(BookingDetails, self).default_get(fields_list)
        print("------------",res)
        return res

    _sql_constraints = [
        ('token_unique', 'UNIQUE(token)', "The No must be unique")
    ]

    def auto_email(self):
        notification=0
        for days in self.search(['|', ('state', '=', 'confirm'), ('state', '=', 'done')]):

            for i in days.patient_name_id:
                for j in self.env['consultancy.details'].search([]):

                    if (i == j.patient_id) and (j.next_date):
                        notification = j.next_date-timedelta(days=days.department_name_ids.days)
                        email_to = days.patient_name_id.email


                    else:
                        pass
                if notification == date.today():


                    subject = 'Consultation Reminder :'
                    body = '''
                                                   Dear '''  " %s" % (j.patient_id.name) + '''
                                                   <p>We Reminder Next Consultation :''' " %s" % (j.next_date) + ''' </p>
                                                   <p>After :''' " %s" % (days.department_name_ids.days) + " Days"''' </p>
                                                   <p>Thanks</p>
                                                   '''

                    mail_values = {
                        'email_to': email_to,
                        'email_from': self.env.user.email,
                        'subject': subject,
                        'body_html': body,
                        'message_type': 'email',
                    }
                    mail_id = self.env['mail.mail'].create(mail_values)
                    mail_id.send(True)

                    # template_id = self.env.ref('ez_hms.patient_details_email_template').id
                    # # template = self.env['mail.template'].browse(template_id)
                    # # template.send_mail(self.id, force_send=True)






class HospitalAppointmentsDetails(models.Model):
    _name = "hospital.booking"
    _description = "Hospital Appointment"

    # doct_id = fields.Many2one('doctor.details', string="Doctor")
    # department_ids =fields.Many2one('hospital.department', string="Department")
    appoint_id = fields.Many2one('booking.details', string="Appointment")
    appoint_from = fields.Datetime(string="From", required=True)
    appoint_to = fields.Datetime(string="To", required=True)
    # amount = fields.Float(string="Amount")
    #
    #
    # @api.onchange('doct_id')
    # def _onchange_doctor(self):
    #     self.amount =  self.doct_id.fees
























