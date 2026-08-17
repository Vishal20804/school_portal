from odoo import api, fields, models


class SchoolStudent(models.Model):
    _name = "school.student"
    _description = "Student"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(required=True, tracking=True)

    partner_id = fields.Many2one(
        "res.partner",
        string="Related Contact",
        tracking=True,
    )

    roll_number = fields.Char(string="Roll Number")
    standard = fields.Char(string="Class / Standard")
    email = fields.Char(related="partner_id.email", store=True, readonly=False)

    mark_ids = fields.One2many("school.mark", "student_id", string="Marks")
    mark_count = fields.Integer(compute="_compute_mark_count")

    total_marks_obtained = fields.Float(compute="_compute_totals", store=True)
    total_marks_max = fields.Float(compute="_compute_totals", store=True)
    percentage = fields.Float(compute="_compute_totals", store=True)

    attendance_ids = fields.One2many('school.attendance','student_id',string='Attendance')  
    total_present = fields.Integer(compute="_compute_attendance_stats", store=True)
    total_absent = fields.Integer(compute="_compute_attendance_stats", store=True)
    # total_late = fields.Integer(compute="_compute_attendance_stats", store=True) 
    attendance_percentage = fields.Float(compute="_compute_attendance_stats",store=True)

    @api.depends('attendance_ids')
    def _compute_attendance_stats(self):
        for student in self:
            total = len(student.attendance_ids)
            present = len(student.attendance_ids.filtered(lambda x:x.status =='present'))
            absent = len(student.attendance_ids.filtered(lambda x:x.status =='absent'))
            # late = len(student.attendance_ids.filtered(lambda x:x.status =='late'))
            student.total_present = present
            student.total_absent = absent
            # student.total_late = late
            student.attendance_percentage = (present / total * 100.0) if total else 0.0


    @api.depends("mark_ids.marks_obtained", "mark_ids.total_marks")
    def _compute_totals(self):
        for student in self:
            obtained = sum(student.mark_ids.mapped("marks_obtained"))
            total = sum(student.mark_ids.mapped("total_marks"))
            student.total_marks_obtained = obtained
            student.total_marks_max = total
            student.percentage = (obtained / total * 100.0) if total else 0.0

    def _compute_mark_count(self):
        for student in self:
            student.mark_count = len(student.mark_ids)

    def action_view_marks(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Marks",
            "res_model": "school.mark",
            "view_mode": "list,form",
            "domain": [("student_id", "=", self.id)],
            "context": {"default_student_id": self.id},
        }


class SchoolMark(models.Model):
    _name = "school.mark"
    _description = "Student Mark"
    _order = "subject"

    student_id = fields.Many2one(
        "school.student", required=True, ondelete="cascade"
    )
    subject = fields.Char(required=True)
    exam = fields.Char(string="Exam / Term")
    marks_obtained = fields.Float(required=True)
    total_marks = fields.Float(required=True, default=100.0)
