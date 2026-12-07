from odoo import models, fields, api
from odoo.exceptions import UserError

class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True ,
        tracking=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True ,
        tracking=True
    )
    start_date = fields.Date(string='Start Date', readonly=True)

    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True , readonly=True)
    deposit_paid = fields.Float(string='Deposit Paid', readonly=True)
    notes = fields.Text(string='Notes' )


    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)




    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        today = fields.Date.today()
        monthly = self.env['real_estate.property'].browse(vals.get('property_id')).price
        deposit = monthly * 0.1
        property_name = self.env['real_estate.property'].browse(vals.get('property_id')).name
        tenant_name = self.env['real_estate.tenant'].browse(vals.get('tenant_id')).name

       ##  if deposit <= 0:   raise UserError("Deposit amount must be positive.")
        # if vals.get('name', 'New') == 'New':
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        vals['monthly_rent'] = monthly
        vals['start_date'] = today
        vals['deposit_paid'] = deposit
        vals['notes'] = f"{property_name} | {tenant_name}"
        return super(Lease, self).create(vals)

    



    def action_mark_as_draft(self):
        for record in self:
            record.write({'state': 'draft'})


    def action_mark_as_active(self):
        for record in self:
            record.write({'state': 'active'})


    def action_mark_as_risk(self):
                    for record in self:
                        record.write({'state': 'at_risk'})


     
    def action_mark_as_expired(self):
                    for record in self:
                        record.write({'state': 'expired'})         



    def get_tenant_in_leases(self):
                      for record in self:
                          record.write({'notes': record.tenant_id.name})                                 