# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm' , 'mail' , 'website' , 'portal' , 'sale' , 'account'],

    # always loaded
    'data': [
    'security/security.xml' ,   
    'security/ir.model.access.csv',
    'views/views.xml',
    'views/templates.xml',
    'views/property_views.xml',
    'views/tenant_views.xml',
    'views/crm_lead_views.xml',
    'wizard/Wizard_lease.xml',
    'wizard/Wizard_payment.xml',
    'wizard/MaintenanceBulkAssignWizard.xml',
    'wizard/lease_bulk_view.xml',
    'report/lease_report.xml',
    "views/lease_views.xml",
    "views/contacts_views.xml",
    'views/lease_payment_views.xml',
    'views/payment_method_views.xml',
    'views/MaintenanceRequest.xml',
    'report/property_report.xml',
    'report/tenant_report.xml',
    'report/report.xml',
    'report/inhearet_report.xml',
    'views/property_templates.xml',
    'views/tenant_templates.xml',
    'data/website_menu_data.xml',   
    'views/portal_templates.xml',
    'views/portal_templates_payments.xml',
    'views/portal_templates_maintenance.xml',
    "data/data.xml",
    'data/lease_automation.xml',
    'data/mail_template_data.xml',
    'views/menu.xml',
    'wizard/lease_report_wizard.xml',
  ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 

}

