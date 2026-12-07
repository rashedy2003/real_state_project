#from pydantic import ValidationError
#from odoo.exceptions import UserError
from odoo import models, fields


class Contact(models.Model):
    _inherit = 'res.partner'

    is_tenant = fields.Boolean(string='Is Tenant', default=False)

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
        ('land', 'Land'),
        ('office', 'Office'),
        ('retail', 'Retail'),
    ], string='Property Type', required=True)

    phone = fields.Char(required=True)

    def toggle_active(self):
        res = super(Contact, self).toggle_active()
        for rec in self:
            rec.write({'comment': 'restored'})
            print('name:', rec.name)
        return res