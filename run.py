import os
from app import create_app, db
from models.user import User
from models.business import Business

app = create_app(os.getenv('FLASK_CONFIG', 'development'))


def init_db():
    with app.app_context():
        db.create_all()

        # Create Default Business
        if not Business.query.first():
            biz = Business(
                name='INAMACALIN FISHING MANAGEMENT',
                currency='USD',
                exchange_rate=1.0000
            )
            db.session.add(biz)

        # Create Default Admin User
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@inamacalin.com',
                full_name='System Administrator',
                role='OWNER',
                is_active=True
            )
            admin.set_password('Admin@12345')
            db.session.add(admin)

        db.session.commit()


if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)