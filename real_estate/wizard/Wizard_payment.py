from odoo import models, fields, api


class LeasePaymentWizard(models.TransientModel):
    _name = 'lease.payment.wizard'
    _description = 'Lease Payment Wizard'

    lease_id = fields.Many2one('real_estate.lease', required=True)
    amount = fields.Float(string='Amount', required=True)
    due_date = fields.Date(string='Due Date', required=True, default=fields.Date.context_today)
    payment_date = fields.Date(string='Payment Date', default=fields.Date.context_today)
    payment_method_id = fields.Many2one('real_estate.payment.method', string='Payment Method', required=True)

    def action_submit_payment(self):
        self.ensure_one()

        payment = self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'amount': self.amount,
            'due_date': self.due_date,
            'payment_date': self.payment_date,
            'payment_method_id': self.payment_method_id.id,
        })

        # Opening the created record
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'lease.payment',
            'res_id': payment.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }