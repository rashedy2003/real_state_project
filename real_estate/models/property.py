from odoo import models, fields, api

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True , readonly=True) 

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
        for record in self:
            record.write({'available': True , 'description': 'This property "{record.name}" is now available for rent.'})



    def mark_as_unavailable(self):
        """Mark property as unavailable"""
        for record in self:
            record.write({'available': False , 'description': f'This property "{record.name}" is currently unavailable for rent.'})




    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        print("Available Properties:", available_properties.mapped('name'))
        for record in available_properties:
            record.write({'description': available_properties.mapped('name')})

    