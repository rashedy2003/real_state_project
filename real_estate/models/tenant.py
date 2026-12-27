from odoo import models, fields, api
from odoo.exceptions import UserError , AccessError
from odoo.exceptions import ValidationError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'

    #to Create chatter and in filed write tracking= true in email and mobile
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', index=True , tracking=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number' , tracking=True)
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth', required=True)
    user_id = fields.Many2one('res.users', string='Related User' , index=True)
    creat_by_api = fields.Boolean(readonly=True)

    paid_amount = fields.Float(string="paid_amount",compute='_compute_revenue')

    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases') 

    count_number_lease = fields.Integer(string='Leases', compute='_compute_lease_count') 

    preferd_payment_method_id = fields.Many2one('real_estate.payment.method', string='Payment Method', tracking=True)

    external_id = fields.Char(string='External ID', copy=False, index=True)

    ## Add age field
    age= fields.Integer(string='Age', readonly=True)
    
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
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            if record.active:
                record.write({'notes': f'The Tenants name is : {record.name}'})
            else:
                record.write({'notes': f'The Tenants name is : {record.name} not active'})




    ## functions calculate age based on date_of_birth, error on empty email

    @api.model
    def create(self, vals):
        """calculate age based on date_of_birth, error on empty email"""
        if not vals.get('email'):
            raise UserError("Email is required to create a tenant.")
        if vals.get('date_of_birth'):
            Today_date = fields.Date.today()
            date_of_birth = fields.Date.from_string(vals['date_of_birth'])
            calc_age = (Today_date - date_of_birth).days // 365
            if calc_age < 18:
                raise UserError("Tenant must be at least 18 years old.")
            vals['age'] = calc_age
        return super(Tenant, self).create(vals)



    ## functions copy


    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        if self.property_type == 'villa':
            default['property_type'] = False
        else:
            default['notes'] = 'Not Villa'
        return super().copy(default)






    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_revenue(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))




    @api.onchange('property_type')
    def _onchange_property_type(self):
        for record in self:
         record.notes=f'The property type is {record.property_type}'







    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for record in self:
            record.count_number_lease = len(record.lease_ids)


    
    def action_view_leases(self):
        self.ensure_one()
        total_lease = self.lease_ids
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_lease')
        if len(total_lease) >1:
            action['domain'] = [('id','in',total_lease.ids)]
        elif len(total_lease) == 1:
            form_view = [(self.env.ref('real_estate.lease_form_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views']if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = total_lease.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action

    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]
        


        # === VALIDATION ===
    @api.constrains('phone', 'mobile')
    def _check_dates(self):
        """Ensure phone and mobile not match """
        for record in self:
            if record.phone and record.mobile:
                if record.phone == record.mobile:
                    raise ValidationError("you should use diffrent mobile number and phone number")



    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_tenant').report_action(self)




        
    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/tenant/excel_export/{self.id}',
            'target': 'self',
        }

