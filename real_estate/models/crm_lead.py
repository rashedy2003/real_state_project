import logging
from odoo import models, fields
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
        ('land', 'Land'),
        ('office', 'Office'),
        ('retail', 'Retail'),
    ], string='Property Type')
    phone = fields.Char(required=True)
    email = fields.Char(required=True)
    is_tenant_created = fields.Boolean(string='Is Tenant Created')

    def toggle_active(self):
        res = super().toggle_active()
        for rec in self:
            rec.write({'description': 'restored'})
        return res

    def create_tenant(self):
        tenant = self.env['real_estate.tenant'].create({
            'name': self.name,
            'property_type': self.property_type,
            'email': self.email_from,
            'phone': self.phone,
        })
        self.write({'is_tenant_created': True})

        return tenant

    def write(self, vals):
        # Validate only when expected_revenue is actually being written.
        # Other writes (oppo_code, stage, active, is_tenant_created, ...)
        # don't contain this key, so they must pass through untouched.
        if 'expected_revenue' in vals:
            revenue = vals['expected_revenue'] or 0
            if revenue <= 5000:
                raise UserError("Expected Revenue must be greater than 5000")
            vals['description'] = f"Expected Revenue: {revenue}"
        return super(CrmLead, self).write(vals)