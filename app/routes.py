from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from . import db, bcrypt
from .models import User, Service, Solicitud

main_bp = Blueprint("main", __name__)

# -------------------
# Registro/Login
# -------------------
@main_bp.route("/")
def index():
    return render_template("index.html")

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if User.query.filter_by(email=email).first():
            flash("El correo ya está registrado.", "danger")
            return redirect(url_for("main.register"))

        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Registro exitoso", "success")
        return redirect(url_for("main.login"))

    return render_template("register.html")

@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            if user.role == "admin":
                return redirect(url_for("main.admin_dashboard"))
            elif user.role == "empleado":
                return redirect(url_for("main.empleado_dashboard"))
            else:
                return redirect(url_for("main.cliente_dashboard"))
        flash("Credenciales incorrectas", "danger")
    return render_template("login.html")

@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))

# -------------------
# Dashboards según rol
# -------------------
@main_bp.route("/admin")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return "No autorizado", 403
    servicios = Service.query.all()
    solicitudes = Solicitud.query.all()
    usuarios = User.query.all()  # necesario para asignar empleados
    return render_template("admin_dashboard.html", servicios=servicios, solicitudes=solicitudes, usuarios=usuarios)

@main_bp.route("/empleado")
@login_required
def empleado_dashboard():
    if current_user.role not in ["empleado", "admin"]:
        return "No autorizado", 403
    servicios = Service.query.filter_by(category="empleado").all()
    solicitudes = Solicitud.query.filter_by(empleado_id=current_user.id).all()
    return render_template("empleado_dashboard.html", servicios=servicios, solicitudes=solicitudes)

@main_bp.route("/cliente")
@login_required
def cliente_dashboard():
    if current_user.role not in ["cliente", "admin"]:
        return "No autorizado", 403
    servicios = Service.query.filter_by(category="cliente").all()
    solicitudes = Solicitud.query.filter_by(cliente_id=current_user.id).all()
    return render_template("cliente_dashboard.html", servicios=servicios, solicitudes=solicitudes)

# -------------------
# Solicitar servicio (cliente)
# -------------------
@main_bp.route("/solicitar/<int:service_id>")
@login_required
def solicitar_servicio(service_id):
    if current_user.role != "cliente":
        return "No autorizado", 403
    solicitud = Solicitud(cliente_id=current_user.id, service_id=service_id)
    db.session.add(solicitud)
    db.session.commit()
    flash("Servicio solicitado", "success")
    return redirect(url_for("main.cliente_dashboard"))

# -------------------
# Asignar empleado a solicitud (admin)
# -------------------
@main_bp.route("/asignar/<int:solicitud_id>", methods=["POST"])
@login_required
def asignar_empleado(solicitud_id):
    if current_user.role != "admin":
        return "No autorizado", 403
    empleado_id = request.form.get("empleado_id")
    solicitud = Solicitud.query.get_or_404(solicitud_id)
    solicitud.empleado_id = int(empleado_id)
    solicitud.status = "en_progreso"
    db.session.commit()
    flash("Empleado asignado correctamente", "success")
    return redirect(url_for("main.admin_dashboard"))

# -------------------
# Cambiar estado de solicitud (empleado)
# -------------------
@main_bp.route("/cambiar_estado/<int:solicitud_id>", methods=["POST"])
@login_required
def cambiar_estado(solicitud_id):
    if current_user.role != "empleado":
        return "No autorizado", 403
    solicitud = Solicitud.query.get_or_404(solicitud_id)
    solicitud.status = request.form["status"]
    db.session.commit()
    flash("Estado actualizado", "success")
    return redirect(url_for("main.empleado_dashboard"))
