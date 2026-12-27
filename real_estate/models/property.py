from odoo.exceptions import ValidationError, AccessError
from odoo import models, fields, api


class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True)

    agent_id = fields.Many2one("res.users", string="Agent", default=lambda self: self.env.user)

    monthly_revenue = fields.Float(string="Monthly Revenue", compute='_compute_monthly_revenue')

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')

    # label changed: it was 'Leases', same as lease_ids (caused a duplicate-label warning)
    count_number_lease = fields.Integer(string='Lease Count', compute='_compute_lease_count')

    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)

    currency_id = fields.Many2one('res.currency', string='Currency',
                                  default=lambda self: self.env.company.currency_id)

    square_feet = fields.Integer(string='Area')
    bathrooms = fields.Integer(string='Bathrooms')
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Deposit')
    external_id = fields.Char(string='External ID', copy=False, index=True)
    creat_by_api = fields.Boolean(readonly=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------
    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,
        })
        return super().copy(default)

    # ------------------------------------------------------------------
    # CRON
    # ------------------------------------------------------------------
    @api.model
    def _cron_auto_change_price(self):
        """Scheduled action: called as model._cron_auto_change_price().

        Placeholder rule: raise the rent of every available property by 5%.
        Replace the body with the real business rule.
        """
        properties = self.search([('available', '=', True)])
        for rec in properties:
            rec.price = rec.price * 1.05

    # ------------------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------------------
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})

    def mark_as_unavailable(self):
        """Mark property as unavailable"""
        for record in self:
            record.write({
                'available': False,
                'description': f'This property "{record.name}" is currently unavailable for rent.',
            })

    def get_available_properties(self):
        available_properties = self.search([('available', '=', True)])
        names = ', '.join(available_properties.mapped('name'))
        # description is a Text field, so write a string, not a list
        for record in available_properties:
            record.write({'description': names})

    def action_make_available(self):
        self.write({'available': True})

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)

    def action_view_leases(self):
        """Single definition (the file had two; the second one silently overrode the first)."""
        self.ensure_one()
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_lease')
        leases = self.lease_ids
        if len(leases) > 1:
            action['domain'] = [('id', 'in', leases.ids)]
            action['context'] = {'default_property_id': self.id}
        elif len(leases) == 1:
            form_view = [(self.env.ref('real_estate.lease_form_view').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [
                    (state, view) for state, view in action['views'] if view != 'form'
                ]
            else:
                action['views'] = form_view
            action['res_id'] = leases.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action

    # ------------------------------------------------------------------
    # COMPUTES
    # ------------------------------------------------------------------
    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda l: l.state not in ('expired', 'cancelled')
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))

    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for record in self:
            record.count_number_lease = len(record.lease_ids)

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------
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

    # ------------------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------------------
    @api.constrains('bedrooms')
    def _check_numofbedrooms(self):
        """Ensure bedrooms not less than 5"""
        for record in self:
            if record.bedrooms < 5:
                raise ValidationError("bedrooms minium 5")

    @api.constrains('price')
    def _check_price(self):
        """Ensure price not 0"""
        for record in self:
            if record.price <= 0:
                raise ValidationError("put price")

    @api.constrains('available_from')
    def _check_availablefrom(self):
        """Ensure available_from is not today or in the past"""
        today = fields.Date.today()
        for record in self:
            if record.available_from and record.available_from <= today:
                raise ValidationError("available must be not today")



    
    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/property/excel_export/{self.id}',
            'target': 'self',
        }


