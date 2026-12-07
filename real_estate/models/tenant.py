from odoo import models, fields, api


class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'

    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', required=True, index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    user_id = fields.Many2one('res.users', string='Related User')
    
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
        ('land', 'Land'),
        ('office', 'Office'),
        ('retail', 'Retail'),
    ], string='Property Type')

    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)

    # === ACTIONS ===
    def get_tenants(self):
        """Get Tenants"""
        for record in self:
            if record.active:
                record.write({'notes': f'The Tenants name is : {record.name}'})
            else:
                record.write({'notes': f'The Tenants name is : {record.name} not active'})