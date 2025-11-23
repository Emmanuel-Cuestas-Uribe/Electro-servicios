from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = "clave_super_segura"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///nelly.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Crear DB si no existe
with app.app_context():
    db.create_all()


def rol_requerido(roles):
    def decorador(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if 'rol' not in session:
                return redirect('/login')
            if session['rol'] not in roles:
                return "No tienes permiso para entrar aquí", 403
            return f(*args, **kwargs)
        return wrapper
    return decorador

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        rol = request.form['rol']

        usuario = Usuario(nombre=nombre, email=email, password=password, rol=rol)
        db.session.add(usuario)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.password, password):

            session['user_id'] = usuario.id
            session['email'] = usuario.email
            session['rol'] = usuario.rol

            # Redirección según rol
            if usuario.rol == "admin":
                return redirect('/admin')
            elif usuario.rol == "empleado":
                return redirect('/empleado')
            else:
                return redirect('/cliente')

        return render_template('login.html', error="Credenciales incorrectas")

    return render_template('login.html')



 # RUTAS PROTEGIDAS POR ROL
@app.route('/admin')
@rol_requerido(['admin'])
def admin_dashboard():
    return "Bienvenido ADMIN"

@app.route('/empleado')
@rol_requerido(['empleado', 'admin'])
def empleado_dashboard():
    return "Zona de empleados"


@app.route('/cliente')
@rol_requerido(['cliente', 'admin'])
def cliente_dashboard():
    return "Zona de clientes"


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


if __name__ == "__main__":
    app.run(debug=True)


@app.route('/admin')
@rol_requerido(['admin'])
def admin_dashboard():
    usuarios = Usuario.query.all()
    servicios = []  # luego podemos crear modelo Servicio
    return render_template('admin_dashboard.html', usuarios=usuarios, servicios=servicios)


@app.route('/empleado')
@rol_requerido(['empleado', 'admin'])
def empleado_dashboard():
    servicios = []  # luego asignamos servicios por técnico
    return render_template('empleado_dashboard.html', servicios=servicios)


@app.route('/cliente')
@rol_requerido(['cliente', 'admin'])
def cliente_dashboard():
    servicios = []  # luego servicios por cliente
    return render_template('cliente_dashboard.html', servicios=servicios)
