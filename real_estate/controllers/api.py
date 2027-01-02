import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from . import api
TOKEN = 'd4a5c70c4daaf2bcc5fecd0f88c208b7f63bdb96'    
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


 @http.route('/api/tenants/<int:tenant_id>/leases', type='http', auth='none', methods=['GET'], csrf=False)
 def list_tenant_leases(self, tenant_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)

        tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id).exists()
        if not tenant:
            return request.make_json_response({
                'status': 'error',
                'message': 'Tenant not found'},
                status=404)

        leases = request.env['real_estate.lease'].sudo().search([('tenant_id', '=', tenant_id)])
        return request.make_json_response({
            'status': 'success',
            'data': [{
                'id': lease.id,
                'name': lease.name,
                'property': lease.property_id.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
                'monthly_rent': lease.monthly_rent,
                'state': lease.state,
            } for lease in leases],
        })


 @http.route('/api/searchlease', type='http', auth='none', methods=['GET'], csrf=False)
 def search_lease(self):

        """
        GET http://localhost:8017/api/searchlease
        """
        ###################################### Task ############################

        key = request.httprequest.headers.get('Authorization', '').replace('Bearer ', '')
        uid = key and request.env['res.users.apikeys']._check_credentials(scope='rpc', key=key)
        if not uid:
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        request.update_env(user=uid)
        user = request.env['res.users'].sudo().browse(uid)


        try:
            body = request.get_json_data()
            date_from = body.get('start')
            date_to = body.get('end')
            if not date_from or not date_to:
                return request.make_json_response({'status': 'error', 'message': 'start and end are required'}, status=400)
            leases = request.env['real_estate.lease'].search([
                ('start_date', '>=', date_from),
                ('start_date', '<=', date_to),
            ])
            return request.make_json_response({
                'status': 'success',
                'data': [{
                    'id': lease.id,
                    'user': user.name,
                    'start_date': (lease.start_date),
                    'end_date': (lease.end_date),
                } for lease in leases],
            })
        except Exception as e:
            return request.make_json_response({'status': 'error', 'message': str(e)}, status=400)





       #@http.route('/api/searchlease', type='http', auth='none', methods=['GET'], csrf=False)
 #def search_lease(self):
       # """
       # GET http://localhost:8017/api/searchlease
      #  """
      #  authorization_token = request.httprequest.headers.get('Authorization', '')
      #  if authorization_token != f'Bearer {TOKEN}':
          #  return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
#
      #  try:
       #     body = request.get_json_data()
         #   date_from = body.get('start')
         #   date_to = body.get('end')
         #   if not date_from or not date_to:
          #      return request.make_json_response({'status': 'error', 'message': 'start and end are required'}, status=400)
          #  leases = request.env['real_estate.lease'].sudo().search([
           #     ('start_date', '>=', date_from),
           #     ('start_date', '<=', date_to),
          #  ])
          #  return request.make_json_response({
           #     'status': 'success',
            #    'data': [{
              #      'id': lease.id,
               #     'start_date': (lease.start_date),
               #     'end_date': (lease.end_date),
              #  } for lease in leases],
           # })
       # except Exception as e:
          #  return request.make_json_response({'status': 'error', 'message': str(e)}, status=400)      