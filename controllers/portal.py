from odoo import http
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
