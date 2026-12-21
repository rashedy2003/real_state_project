from odoo.exceptions import ValidationError
from odoo import models, fields, api
from odoo.exceptions import AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True )

  

    agent_id = fields.Many2one("res.users", string="Agent", default=lambda self: self.env.user)


    monthly_revenue = fields.Float(string="Monthly Revenue",compute='_compute_monthly_revenue')

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')    

    count_number_lease = fields.Integer(string='Leases', compute='_compute_lease_count')   

    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)


    square_feet = fields.Integer(string='Area')
    bathrooms = fields.Integer(string='Bathrooms')
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Deposit')

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)





    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,
        })
        return super().copy(default)




        
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})



    def mark_as_unavailable(self):
        """Mark property as unavailable"""
        for record in self:
            record.write({'available': False , 'description': f'This property "{record.name}" is currently unavailable for rent.'})




    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        print("Available Properties:", available_properties.mapped('name'))
        for record in available_properties:
            record.write({'description': available_properties.mapped('name')})









    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))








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




    def is_available_for_period(self, start, end):
        """True if no active lease overlaps with the given period"""
        self.ensure_one()
        overlapping = self.lease_ids.filtered(
            lambda l: l.state not in ('expired', 'cancelled')
            and l.start_date and l.end_date
            and l.start_date <= end
            and l.end_date >= start
        )
        return not overlapping




        # === VALIDATION ===
    @api.constrains('bedrooms')
    def _check_numofbedrooms(self):
        """Ensure bedrooms not less than 5"""
        for record in self:
            if record.bedrooms < 5 :
                    raise ValidationError("bedrooms minium 5")



    @api.constrains('price')
    def _check_price(self):
        """Ensure price not 0"""
        for record in self:
            if record.price <= 0 :
                    raise ValidationError("put price")


    @api.constrains('available_from')
    def _check_availablefrom (self):
        today=fields.Date.today()
        "Ensure availablefrom not tody or yestrday"
        for record in self:
            if record.available_from and record.available_from <= today  :
                    raise ValidationError("available must be not today")                 



  
    def action_make_available(self):
        self.write({'available': True})