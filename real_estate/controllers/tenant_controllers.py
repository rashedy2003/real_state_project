from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    @http.route(['/tenants', '/tenant'], type='http', auth='public', website=True)
    def tenant_listing(self, **kw):

        tenants = request.env['real_estate.tenant'].sudo().search(
            [],
            order='date_joined desc, id desc'
        )

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
        })