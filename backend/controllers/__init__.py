from . import auth_controller, project_controller, task_controller, web_controller, workspace_controller

def register_controllers(app):
    for c in (auth_controller, project_controller, task_controller, workspace_controller):
        app.register_blueprint(c.bp, url_prefix="/api/v1")
    app.register_blueprint(web_controller.bp)
