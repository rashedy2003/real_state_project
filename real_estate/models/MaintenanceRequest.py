from odoo.exceptions import UserError, AccessError, ValidationError
from datetime import timedelta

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


    def _cron_auto_complete_task(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        not_completed_tasks = self.search([
            ('state', '!=','done'),
        ])
        for task in not_completed_tasks:
            if task.scheduled_date:
                if task.scheduled_date < today:
                    task.write({'state' : 'done'})
            else:
                task.write({'scheduled_date' : tomorrow})    


    def _cron_send_maintenance_requests_email(self):
        """Send daily email to each maintenance user with tomorrow's assigned requests."""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        template = self.env.ref(
            'real_estate.email_template_maintenance_requests', raise_if_not_found=False
        )
        if not template:
            return

        tomorrow_requests = self.search([
            ('assigned_to', '!=', False),
            ('scheduled_date', '=', tomorrow),
            ('state', 'not in', ['done', 'cancelled']),
        ])
        issue_labels = dict(self._fields['issue_type'].selection)

        for user in tomorrow_requests.mapped('assigned_to'):
            user_requests = tomorrow_requests.filtered(lambda r: r.assigned_to == user)
            recipient_email = user.email or user.partner_id.email
            if not recipient_email:
                for req in user_requests:
                    req.message_post(
                        body=f"Could not send email to {user.name}: no email address."
                    )
                continue

            template.with_context(
                requests=user_requests,
                tomorrow=tomorrow,
                issue_labels=issue_labels,
            ).send_mail(user.id, force_send=True)

            for req in user_requests:
                req.message_post(body=f"email sent to {user.name}")             