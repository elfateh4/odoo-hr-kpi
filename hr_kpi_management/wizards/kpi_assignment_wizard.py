# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import datetime, date
from dateutil.relativedelta import relativedelta


class KpiAssignmentWizard(models.TransientModel):
    _name = 'kpi.assignment.wizard'
    _description = 'KPI Assignment Wizard'

    template_id = fields.Many2one(
        'kpi.template',
        string='KPI Template',
        domain="[('active', '=', 'true')]",
        required=True,
        help='Template containing KPIs to assign'
    )
    
    employee_ids = fields.Many2many(
        'hr.employee',
        string='Employees',
        required=True,
        help='Employees to assign KPIs to'
    )
    
    metric_ids = fields.Many2many(
        'kpi.metric',
        string='KPI Metrics',
        domain="[('active', '=', 'true')]",
        help='Specific metrics to assign (leave empty to use all from template)'
    )
    
    period_start = fields.Date(
        string='Period Start',
        default=lambda self: fields.Date.today().replace(day=1),
        required=True,
        help='Start date for KPI evaluation period'
    )
    
    frequency = fields.Selection([
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ], string='Frequency', default='monthly', required=True,
       help='Frequency for KPI evaluation periods')
    
    number_of_periods = fields.Integer(
        string='Number of Periods',
        default=1,
        required=True,
        help='How many periods to create in advance'
    )
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
    ], string='Initial State', default='draft', required=True,
       help='Initial state for created KPI records')
    
    skip_existing = fields.Selection([
        ('yes', 'Yes - Skip Existing'),
        ('no', 'No - Allow Duplicates'),
    ], string='Skip Existing Records', default='yes', required=True,
       help='Skip creating records that already exist for the same employee, metric, and period')
    
    # Summary fields
    total_records_to_create = fields.Integer(
        string='Total Records to Create',
        compute='_compute_total_records',
        help='Total number of KPI records that will be created'
    )
    
    summary_text = fields.Html(
        string='Summary',
        compute='_compute_summary',
        help='Summary of what will be created'
    )

    @api.onchange('template_id')
    def _onchange_template_id(self):
        """Update metric_ids and employee_ids based on template"""
        if self.template_id:
            # Set metrics from template
            self.metric_ids = [(6, 0, self.template_id.kpi_ids.ids)]
            
            # Set employees from template
            employees = self.template_id.get_applicable_employees()
            self.employee_ids = [(6, 0, employees.ids)]

    @api.depends('employee_ids', 'metric_ids', 'number_of_periods', 'skip_existing', 'period_start', 'frequency')
    def _compute_total_records(self):
        """Compute total number of records to create"""
        for wizard in self:
            if not wizard.employee_ids or not wizard.metric_ids:
                wizard.total_records_to_create = 0
                continue
            
            total = len(wizard.employee_ids) * len(wizard.metric_ids) * wizard.number_of_periods
            
            if wizard.skip_existing == 'yes':
                # Count existing records to subtract
                existing_count = 0
                periods = wizard._get_periods()
                
                for employee in wizard.employee_ids:
                    for metric in wizard.metric_ids:
                        for period_start, period_end in periods:
                            existing = self.env['kpi.record'].search([
                                ('employee_id', '=', employee.id),
                                ('metric_id', '=', metric.id),
                                ('period_start', '=', period_start),
                                ('period_end', '=', period_end)
                            ], limit=1)
                            if existing:
                                existing_count += 1
                
                total -= existing_count
            
            wizard.total_records_to_create = max(0, total)

    @api.depends('employee_ids', 'metric_ids', 'total_records_to_create', 'frequency', 'number_of_periods')
    def _compute_summary(self):
        """Compute summary text"""
        for wizard in self:
            if not wizard.employee_ids or not wizard.metric_ids:
                wizard.summary_text = "<p>Please select employees and metrics to see summary.</p>"
                continue
            
            html = f"""
            <div class="o_field_html">
                <h4>Assignment Summary</h4>
                <ul>
                    <li><strong>Employees:</strong> {len(wizard.employee_ids)} selected</li>
                    <li><strong>KPI Metrics:</strong> {len(wizard.metric_ids)} selected</li>
                    <li><strong>Frequency:</strong> {dict(wizard._fields['frequency'].selection)[wizard.frequency]}</li>
                    <li><strong>Periods:</strong> {wizard.number_of_periods}</li>
                    <li><strong>Records to Create:</strong> {wizard.total_records_to_create}</li>
                </ul>
                
                <h5>Selected Employees:</h5>
                <ul>
                    {''.join([f'<li>{emp.name} ({emp.department_id.name if emp.department_id else "No Department"})</li>' for emp in wizard.employee_ids[:10]])}
                    {f'<li><em>... and {len(wizard.employee_ids) - 10} more</em></li>' if len(wizard.employee_ids) > 10 else ''}
                </ul>
                
                <h5>Selected KPIs:</h5>
                <ul>
                    {''.join([f'<li>{metric.name} (Target: {metric.target_value} {dict(metric._fields["unit"].selection)[metric.unit]})</li>' for metric in wizard.metric_ids[:5]])}
                    {f'<li><em>... and {len(wizard.metric_ids) - 5} more</em></li>' if len(wizard.metric_ids) > 5 else ''}
                </ul>
            </div>
            """
            wizard.summary_text = html

    def _get_periods(self):
        """Get list of (period_start, period_end) tuples"""
        periods = []
        current_start = self.period_start
        
        for i in range(self.number_of_periods):
            if self.frequency == 'monthly':
                period_end = current_start + relativedelta(day=31)
                next_start = current_start + relativedelta(months=1)
            else:  # quarterly
                # Calculate end of quarter
                quarter_month = ((current_start.month - 1) // 3 + 1) * 3
                period_end = current_start.replace(month=quarter_month, day=1) + relativedelta(day=31)
                next_start = current_start + relativedelta(months=3)
            
            periods.append((current_start, period_end))
            current_start = next_start
        
        return periods

    @api.constrains('number_of_periods')
    def _check_number_of_periods(self):
        """Validate number of periods"""
        for wizard in self:
            if wizard.number_of_periods < 1 or wizard.number_of_periods > 12:
                raise UserError("Number of periods must be between 1 and 12")

    def action_assign_kpis(self):
        """Create KPI records for selected employees and metrics"""
        self.ensure_one()
        
        if not self.employee_ids or not self.metric_ids:
            raise UserError("Please select both employees and KPI metrics")
        
        records_created = 0
        periods = self._get_periods()
        kpi_records = self.env['kpi.record']
        
        for employee in self.employee_ids:
            # Get employee's active contract
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', employee.id),
                ('state', '=', 'open'),
                ('date_start', '<=', self.period_start),
                '|',
                ('date_end', '=', False),
                ('date_end', '>=', self.period_start)
            ], limit=1)
            
            for metric in self.metric_ids:
                periods_list = self._get_periods()
                for period_tuple in periods_list:
                    period_start, period_end = period_tuple
                    # Check if record already exists
                    if self.skip_existing == 'yes':
                        existing = self.env['kpi.record'].search([
                            ('employee_id', '=', employee.id),
                            ('metric_id', '=', metric.id),
                            ('period_start', '=', period_start),
                            ('period_end', '=', period_end)
                        ], limit=1)
                        
                        if existing:
                            continue
                    
                    # Create KPI record
                    vals = {
                        'employee_id': employee.id,
                        'contract_id': contract.id if contract else False,
                        'metric_id': metric.id,
                        'period_start': period_start,
                        'period_end': period_end,
                        'state': self.state,
                    }
                    
                    kpi_records |= self.env['kpi.record'].create(vals)
                    records_created += 1
        
        # Show success message
        message = f"Successfully created {records_created} KPI records"
        
        if records_created == 0:
            message = "No new KPI records were created (all records already exist)"
        
        # Return action to view created records
        return {
            'type': 'ir.actions.act_window',
            'name': 'Created KPI Records',
            'res_model': 'kpi.record',
            'view_mode': 'list,form',
            'domain': [('id', 'in', kpi_records.ids)],
            'context': {
                'search_default_group_by_employee': 1,
            },
            'target': 'current',
        }
