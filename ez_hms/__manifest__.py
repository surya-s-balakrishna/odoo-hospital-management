{
    'name': 'HMS DEMO',
    'version': '14.0.2.1.0',
    'summary': 'Hospital management software',
    'sequence': 10,
    'description': """Hospital management software""",
    'category': 'Tutorials',


    'license': 'AGPL-3',
    'depends': [
        'fleet','stock','product','sale',
        'report_xlsx'
    ],
    'data':[

        'security/ir.model.access.csv',
        'security/security.xml',
        'data/service_product.xml',
        'data/sequence.xml',
        'data/email_template.xml',
        'data/auto_email_cron_data.xml',

        'wizard/search_booking_view.xml',
        'wizard/search_period_view.xml',
        'views/booking_details_view.xml',
        'views/patient_details_view.xml',
        'views/fleet_view.xml',
        'views/department_details.xml',
        'views/doctor_details_view.xml',
        'views/consultation_view.xml',


        # 'views/invoice_view.xml',
        'report/report.xml',
        'report/consultation_period_report.xml',
        'report/consultation_xls_report.xml',


    ],
    'demo': [],
    'qweb': [],

    'installable': True,
    'application': True,
    'auto_install': False,
}
