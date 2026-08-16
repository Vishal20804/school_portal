{
    'name': 'School Student Portal',
    'version': '19.0.0.0',
    'category': 'Website',
    'summary': 'School Student Portal module for Odoo 19',
    'author': 'Vishal',
    'depends': ['portal', 'mail'],
    'data': [
        'security/school_security.xml',
        'security/ir.model.access.csv',
        'views/school_student_views.xml',
        'views/portal_templates.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
