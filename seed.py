from config import Config
from database import db
from models import User, Project, TestCase, TestExecution, Bug
from flask import Flask
from datetime import datetime, timedelta

def migrate_database(app=None):
    if app:
        with app.app_context():
            _do_migration()
    else:
        _do_migration()

def _do_migration():
    admin_users = User.query.filter((User.username == 'admin') | (User.role == 'Admin')).all()
    if admin_users:
        for u in admin_users:
            if u.username == 'admin':
                u.username = 'qa_manager'
                u.set_password('qa_manager123')
            u.role = 'QA Manager'
        db.session.commit()

def seed_database(app=None):
    if app is None:
        app = Flask(__name__)
        app.config.from_object(Config)
        db.init_app(app)

    with app.app_context():
        db.create_all()
        _do_migration()

        # Check if users already exist
        if User.query.first():
            print("Database already seeded.")
            return

        print("Seeding database with demo accounts, automated test cases, and initial data...")

        # 1. Demo Users
        qa_manager = User(username='qa_manager', role='QA Manager')
        qa_manager.set_password('qa_manager123')

        tester = User(username='tester', role='Tester')
        tester.set_password('tester123')

        fixer = User(username='fixer', role='Bug Fixer')
        fixer.set_password('fixer123')

        db.session.add_all([qa_manager, tester, fixer])
        db.session.commit()

        # 2. Seed Projects
        p1 = Project(
            project_name='Library Management System',
            description='Automated system for book cataloging, member issue/return workflows, and fine processing.',
            status='Active',
            created_by=qa_manager.id
        )
        p2 = Project(
            project_name='E-Commerce Website',
            description='Online store with payment gateway, shopping cart, product catalog, and order tracking.',
            status='Active',
            created_by=qa_manager.id
        )
        p3 = Project(
            project_name='Hospital Management System',
            description='Patient registration, doctor scheduling, electronic medical records, and billing.',
            status='On Hold',
            created_by=qa_manager.id
        )

        db.session.add_all([p1, p2, p3])
        db.session.commit()

        # 3. Seed Manual & Automated Test Cases
        tc1 = TestCase(
            custom_test_id='TC001',
            project_id=p1.project_id,
            title='Valid Member Login Test',
            module='Authentication',
            description='Verify that registered library members can log in using valid credentials.',
            preconditions='Member record exists in system with active status.',
            test_steps='1. Open Login URL\n2. Enter valid username\n3. Enter valid password\n4. Click Submit',
            test_data='Username: member1, Password: Password123',
            expected_result='User is authenticated and redirected to Member Dashboard.',
            actual_result='User reached dashboard successfully.',
            priority='High',
            execution_type='Manual',
            status='Passed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        tc2 = TestCase(
            custom_test_id='TC002',
            project_id=p1.project_id,
            title='Search Book by ISBN',
            module='Catalog',
            description='Ensure member can search book catalog using 13-digit ISBN string.',
            preconditions='Book catalog loaded with sample ISBN records.',
            test_steps='1. Go to Catalog search page\n2. Select ISBN filter\n3. Enter 978-3-16-148410-0\n4. Click Search',
            test_data='ISBN: 978-3-16-148410-0',
            expected_result='Single matching book "Clean Code" displayed in results table.',
            actual_result='Search returned 500 Internal Server Error when hyphen included.',
            priority='Critical',
            execution_type='Manual',
            status='Failed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        tc3 = TestCase(
            custom_test_id='TC003',
            project_id=p1.project_id,
            title='Issue Book to Member with Max Limit Reached',
            module='Circulation',
            description='Verify system blocks issuing book if member has reached maximum 3 borrowed books.',
            preconditions='Member currently holds 3 active borrowed items.',
            test_steps='1. Open Issue Book page\n2. Enter Member ID\n3. Scan Book Barcode\n4. Click Issue',
            test_data='Member ID: M-104, Book Barcode: B-509',
            expected_result='System displays error badge "Maximum borrow limit (3) exceeded".',
            actual_result='Not Executed yet.',
            priority='Medium',
            execution_type='Manual',
            status='Not Executed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        tc4 = TestCase(
            custom_test_id='TC004',
            project_id=p2.project_id,
            title='Payment Checkout via Credit Card',
            module='Payment Gateway',
            description='Verify Stripe sandbox credit card transaction completes cart order.',
            preconditions='Shopping cart contains at least 1 item. Stripe sandbox key configured.',
            test_steps='1. Proceed to Checkout\n2. Select Credit Card\n3. Enter Card 4242...\n4. Click Pay Now',
            test_data='Card: 4242 4242 4242 4242, CVV: 123, Exp: 12/28',
            expected_result='Order confirmation screen displayed with unique Order ID.',
            actual_result='Payment processing timed out on gateway callback.',
            priority='Critical',
            execution_type='Manual',
            status='Failed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        tc5 = TestCase(
            custom_test_id='TC005',
            project_id=p2.project_id,
            title='Add Product to Wishlist',
            module='Wishlist',
            description='Verify logged-in user can add items to personal wishlist.',
            preconditions='User is logged in.',
            test_steps='1. Navigate to Product detail\n2. Click Heart icon\n3. Open Wishlist drawer',
            test_data='Product ID: PROD-99',
            expected_result='Product appears in wishlist grid.',
            actual_result='Product added successfully.',
            priority='Low',
            execution_type='Manual',
            status='Passed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        # 3b. Seed Automated Test Cases (Selenium Webdriver Script Linked)
        tc6 = TestCase(
            custom_test_id='TC006',
            project_id=p1.project_id,
            title='Automated Valid Portal Login',
            module='Authentication',
            description='Selenium WebDriver script fills valid credentials (demouser/demopass123) into local demo portal and asserts success banner.',
            preconditions='Local demo login target endpoint active at /demo-login.',
            test_steps='1. Open /demo-login\n2. Enter username demouser\n3. Enter password demopass123\n4. Submit and verify success banner',
            test_data='URL: http://127.0.0.1:5000/demo-login',
            expected_result='Selenium verifies page title and presence of success alert element.',
            actual_result='Not Executed yet.',
            priority='High',
            execution_type='Automated',
            automation_script='Valid Login Test',
            target_url='http://127.0.0.1:5000/demo-login',
            browser='Chrome',
            status='Not Executed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        tc7 = TestCase(
            custom_test_id='TC007',
            project_id=p1.project_id,
            title='Automated Invalid Credentials Assertion',
            module='Authentication',
            description='Selenium WebDriver submits bad credentials to /demo-login and verifies error alert rendering.',
            preconditions='Local demo portal running.',
            test_steps='1. Open /demo-login\n2. Enter invalid password\n3. Submit and verify error element',
            test_data='URL: http://127.0.0.1:5000/demo-login',
            expected_result='Selenium asserts error element text "Invalid username or password".',
            actual_result='Not Executed yet.',
            priority='Medium',
            execution_type='Automated',
            automation_script='Invalid Login Test',
            target_url='http://127.0.0.1:5000/demo-login',
            browser='Chrome',
            status='Not Executed',
            created_by=tester.id,
            assigned_to=tester.id
        )

        db.session.add_all([tc1, tc2, tc3, tc4, tc5, tc6, tc7])
        db.session.commit()

        # 4. Seed Test Executions
        exec1 = TestExecution(
            test_id=tc1.id,
            executed_by=tester.id,
            execution_date=datetime.utcnow() - timedelta(days=2),
            execution_type='Manual',
            status='Passed',
            expected_result=tc1.expected_result,
            actual_result='User reached dashboard successfully.',
            comments='Manual smoke test passed smoothly.'
        )

        exec2 = TestExecution(
            test_id=tc2.id,
            executed_by=tester.id,
            execution_date=datetime.utcnow() - timedelta(days=1),
            execution_type='Manual',
            status='Failed',
            expected_result=tc2.expected_result,
            actual_result='Search returned 500 Internal Server Error when hyphen included.',
            comments='Uncaught exception in string regex parser.'
        )

        exec3 = TestExecution(
            test_id=tc4.id,
            executed_by=tester.id,
            execution_date=datetime.utcnow() - timedelta(hours=5),
            execution_type='Manual',
            status='Failed',
            expected_result=tc4.expected_result,
            actual_result='Payment processing timed out on gateway callback.',
            comments='Stripe webhook timeout after 30000ms.'
        )

        db.session.add_all([exec1, exec2, exec3])
        db.session.commit()

        # 5. Seed Bugs
        bug1 = Bug(
            test_id=tc2.id,
            project_id=p1.project_id,
            title='ISBN Search crashes with 500 error when hyphens are present',
            description='Catalog search throws unhandled ValueError when parsing hyphens in ISBN inputs.',
            steps_to_reproduce='1. Open Catalog Search\n2. Enter "978-3-16-148410-0"\n3. Click Search',
            expected_result='Display matching book or empty search result.',
            actual_result='500 Internal Server Error page.',
            severity='Critical',
            priority='High',
            assigned_to=fixer.id,
            status='ASSIGNED',
            source='Manual Testing',
            created_by=tester.id
        )

        bug2 = Bug(
            test_id=tc4.id,
            project_id=p2.project_id,
            title='Stripe checkout gateway callback timeout on sandbox mode',
            description='Checkout fails during card token exchange due to hardcoded timeout value.',
            steps_to_reproduce='1. Add item to cart\n2. Enter test card\n3. Click Pay Now',
            expected_result='Order confirmed within 3 seconds.',
            actual_result='Gateway timeout alert displayed after 30 seconds.',
            severity='Critical',
            priority='Critical',
            assigned_to=fixer.id,
            status='OPEN',
            source='Manual Testing',
            created_by=tester.id
        )

        db.session.add_all([bug1, bug2])
        db.session.commit()

        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
