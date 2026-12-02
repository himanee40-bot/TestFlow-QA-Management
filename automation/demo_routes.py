from flask import Blueprint, render_template, request

demo_bp = Blueprint('demo', __name__)

@demo_bp.route('/demo-login', methods=['GET', 'POST'])
def demo_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if username == 'demouser' and password == 'demopass123':
            return render_template('demo_login.html', success=True)
        else:
            return render_template('demo_login.html', error=True)

    return render_template('demo_login.html')
