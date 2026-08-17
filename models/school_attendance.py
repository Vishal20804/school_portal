from odoo import models , fields , api , _ 

class SchoolAttendance(models.Model):
    _name = 'school.attendance'
    _description = 'School Attendance'
    _rec_name = 'student_id'
    _order = 'date desc'
    
    student_id = fields.Many2one('school.student',string='Student' , ondelete = 'cascade' , required=True)
    date = fields.Date(string='Date',default=fields.Date.today())
    status = fields.Selection([
            ("present",'Present'),
            ("absent",'Absent'),
            ("late",'Late'),
        ],string='Status',required=True)

    remark = fields.Text(string='Remark')
    