from odoo.exceptions import UserError, AccessError, ValidationError

from odoo import models, fields, api


class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Title')
    lease_id = fields.Many2one(
        'real_estate.lease',
        domain="[('state', 'not in', ['draft', 'cancelled', 'expired'])]",
        string='Lease',
        required=True,
        ondelete='cascade',
    )
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)

    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)

    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost', store=True)
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for record in self:
            record.total_cost = record.actual_cost * 1.3

    @api.onchange('scheduled_date')
    def _onchange_scheduled_date(self):
        if self.scheduled_date and self.scheduled_date <= fields.Date.context_today(self):
            self.scheduled_date = False
            return {
                'warning': {
                    'title': 'Invalid Date',
                    'message': 'Scheduled date must be after today.',
                }
            }