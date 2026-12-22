# -*- coding: utf-8 -*-
from odoo import api, models


class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        tenants = self.env['real_estate.tenant'].browse(docids)

        tenants_data = []
        for tenant in tenants:
            leases = []
            for lease in tenant.lease_ids:
                leases.append({
                    'lease_name': lease.name,
                    'property_name': lease.property_id.name,
                    'start_date': lease.start_date,
                    'end_date': lease.end_date,
                })
            tenants_data.append({
                'name': tenant.name,
                'email': tenant.email,
                'phone': tenant.phone,
                'leases': leases,
            })

        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.tenant',
            'docs': tenants,
            'tenants_data': tenants_data,
        }