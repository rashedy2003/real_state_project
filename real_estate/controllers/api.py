import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from . import api

class RealEstateAPI(http.Controller):

 @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
 def get_property(self, property_id):  
        
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


 @http.route('/api/tenant/<int:tenant_id>', type='http', auth='public', methods=['GET'], csrf=False)

 def get_tenant(self, tenant_id):  
        
        """
        GET http://localhost:8017/api/tenant/23
        """
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            
            if not tenant.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'name': tenant.name,
                    'email': tenant.email,
                    'date_joined': fields.Date.to_string(tenant.date_joined),
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )


 @http.route('/api/lease/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)

 def get_lease(self, lease_id):  
        
        """
        GET http://localhost:8017/api/lease/23
        """
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'name': lease.name,
                    'property_id': lease.property_id.name,
                    'tenant_id': lease.tenant_id.name,
                    'start_date': fields.Date.to_string(lease.start_date),
                    'end_date': fields.Date.to_string(lease.end_date),


                 'maintenance_requests': [
                    {
                        'name': maintenance.name,
                    }
                    for maintenance in lease.maintenance_ids
                ],

                'payments': [
                    {
                        'name': payment.name,
                    }
                    for payment in lease.payment_ids
                ],
            }

      
                }
            
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

 @http.route('/api/contacts', type='http', auth='public', methods=['GET'], csrf=False)

 def get_contacts(self):  
        
        """
        GET http://localhost:8017/api/contacts/23
        """
        try:
            contacts = request.env['res.partner'].sudo().search([('is_tenant', '=', True)])

            data = {
                'status': 'success',
                'data': [{
                'name': contact.name
                }
                 for contact in contacts   
                  ]
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
