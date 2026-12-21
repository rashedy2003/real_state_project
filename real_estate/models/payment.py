from odoo import models, fields, api
from odoo.exceptions import ValidationError

class PaymentMethod(models.Model):
    _name = 'real_estate.payment.method'
    _description = 'Real Estate Payment Method'

    name = fields.Char(string='Name', required=True)


class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'

    name = fields.Char(string='Reference', required=True, copy=False, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade')
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one('real_estate.payment.method', string='Payment Method', tracking=True)



    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('lease.payment') or 'New'
        return super().create(vals_list)




        # === VALIDATION ===
    @api.constrains('payment_method_id', 'lease_id.tenant_id.preferd_payment_method_id')
    def _check_payment_method_id(self):
        """Ensure payment method matches the tenant payment method"""
        for rec in self:
            if  rec.lease_id.tenant_id.preferd_payment_method_id and rec.payment_method_id:
                if rec.lease_id.tenant_id.preferd_payment_method_id !=rec.payment_method_id :
                 raise ValidationError ("not match payment")