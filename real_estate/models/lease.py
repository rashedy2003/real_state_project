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



    created_by = fields.Many2one(
        'res.users',
        string='Created By',
        default=lambda self: self.env.user,
        readonly=True,
        copy=False
    )

    

    start_date = fields.Date(string='Start Date', readonly=True)

    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True , readonly=True)
    deposit_paid = fields.Float(string='Deposit Paid', readonly=True)
    notes = fields.Text(string='Notes' )
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True) 
    total_price = fields.Integer(string='Total Price',  compute='_compute_total_price', store=True)
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')

    payment_ids=fields.One2many('lease.payment' , 'lease_id' , string='Payments'  )
    total_payment=fields.Float(compute="_compute_total_payment" , string='Total Payment')

    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    


    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)




    maintenance_ids = fields.One2many('maintenance.request', 'lease_id', string='Maintenance Requests')
    total_maintenance_cost = fields.Float(
    string='Total Maintenance Cost',
    compute='_compute_total_maintenance_cost',
    store=True,)



    @api.depends('maintenance_ids.total_cost')
    def _compute_total_maintenance_cost(self):
        for record in self:
            record.total_maintenance_cost = sum(record.maintenance_ids.mapped('total_cost'))


    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        today = fields.Date.today()
        monthly = self.env['real_estate.property'].browse(vals.get('property_id')).price
        deposit = 0.0
        if self.env.user.has_group('real_estate.group_tenant_manager'):
            deposit = monthly * 0.1
        elif self.env.user.has_group('real_estate.group_tenant'):
            deposit = monthly * 0.2
        property_name = self.env['real_estate.property'].browse(vals.get('property_id')).name
        tenant_name = self.env['real_estate.tenant'].browse(vals.get('tenant_id')).name
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        vals['monthly_rent'] = monthly
        vals['start_date'] = today
        vals['deposit_paid'] = deposit
        vals['notes'] = f"{property_name} | {tenant_name}"
        return super(Lease, self).create(vals)







    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0


         
    @api.depends('duration_months', 'monthly_rent')
    def _compute_total_price(self):
        for record in self:
          if record.duration_months and record.monthly_rent:
                        total_price = record.duration_months * record.monthly_rent
                        record.total_price = round(total_price)
          else:
                        record.total_price = 0




    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False





    @api.depends('payment_ids' , 'payment_ids.amount')
    def _compute_total_payment(self):
          for rec in self:
             rec.total_payment = sum(rec.payment_ids.mapped('amount'))   

    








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



    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})                                                    


    def action_print_lease_report(self):
     return self.env.ref('real_estate.action_report_lease_summary').report_action(self)        