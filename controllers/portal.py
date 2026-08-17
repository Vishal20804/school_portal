from odoo import http , fields
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class SchoolStudentPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id
        values["student_count"] = request.env["school.student"].search_count(
            [("partner_id", "=", partner.id)]
        )
        return values

    def _get_student_domain(self):
        return [("partner_id", "=", request.env.user.partner_id.id)]

    @http.route(
        ["/my/students", "/my/students/page/<int:page>"],
        type="http",
        auth="user",
        website=True,
    )
    def portal_my_students(self, page=1, sortby=None, **kw):
        Student = request.env["school.student"]
        domain = self._get_student_domain()

        searchbar_sortings = {
            "name": {"label": "Name", "order": "name asc"},
            "standard": {"label": "Class", "order": "standard asc"},
        }
        sortby = sortby or "name"
        order = searchbar_sortings[sortby]["order"]

        student_count = Student.search_count(domain)
        pager = portal_pager(
            url="/my/students",
            url_args={"sortby": sortby},
            total=student_count,
            page=page,
            step=self._items_per_page,
        )
        students = Student.search(
            domain, order=order, limit=self._items_per_page, offset=pager["offset"]
        )

        values = {
            "students": students,
            "page_name": "students",
            "pager": pager,
            "default_url": "/my/students",
            "searchbar_sortings": searchbar_sortings,
            "sortby": sortby,
        }
        return request.render("school_portal.portal_my_students", values)

    @http.route(["/my/students/<int:student_id>"], type="http", auth="user", website=True)
    def portal_student_detail(self, student_id, **kw):
        student = request.env["school.student"].browse(student_id)
        if not student.exists() or student.partner_id != request.env.user.partner_id:
            return request.redirect("/my")

        values = {
            "student": student,
            "page_name": "student_detail",
        }
        return request.render("school_portal.portal_student_detail", values)

    @http.route(["/my/attendance"],type="http",auth="user",website=True)
    def portal_my_attendance(self,**kw):
        partner = request.env.user.partner_id 
        students = request.env['school.student'].search([('partner_id','=',partner.id)])
        today = fields.Date.today()

        attendances = request.env['school.attendance'].search([
            ('student_id','in',students.ids),
        ],order = "date desc")
        today_attendances = attendances.filtered(lambda a: a.date == today)
        today_student_ids = today_attendances.mapped("student_id.id")
        values = {
            "partner": partner,
            "students": students,
            "attendances": attendances,
            "today": today,
            "today_student_ids": today_student_ids,
            "today_attendances": today_attendances,
            "page_name": "attendance",
        }
        return request.render("school_portal.portal_my_attendance", values)


    @http.route(["/my/attendance/mark"], type="http", auth="user", website=True, methods=["POST"])
    def portal_mark_attendance(self, student_id=None, status=None, **kw):
        if student_id and status in ["present", "absent"]:
            student = request.env["school.student"].browse(int(student_id))
            
            # Security check: Ensure student belongs to logged in user
            if student.partner_id == request.env.user.partner_id:
                today = fields.Date.today()
                
                # Check if already marked today
                existing = request.env["school.attendance"].search([
                    ("student_id", "=", student.id),
                    ("date", "=", today)
                ], limit=1)
                
                if not existing:
                    request.env["school.attendance"].sudo().create({
                        "student_id": student.id,
                        "date": today,
                        "status": status,
                        "remark": "Self-marked from Portal",
                    })
        return request.redirect("/my/attendance")