from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import timedelta,datetime,date

class LeaseReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_lease_summary'
    _description = 'Lease Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        leases = self.env['real_estate.lease'].browse(docids)

        # Get maintenance requests for each lease
        lease_maintenance = {}

        for lease in leases:
            lease_maintenance[lease.id] = self.env['maintenance.request'].search([
                ('lease_id', '=', lease.id),
            ])

        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.lease',
            'docs': leases,
            'lease_maintenance': lease_maintenance,
            'report_date': datetime.now(),
        }
