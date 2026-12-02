from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(32), nullable=False, default='Tester') # QA Manager, Tester, Bug Fixer
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    projects_created = db.relationship('Project', backref='creator', lazy=True)
    test_cases_created = db.relationship('TestCase', foreign_keys='TestCase.created_by', backref='creator', lazy=True)
    executions = db.relationship('TestExecution', backref='executor', lazy=True)
    bugs_created = db.relationship('Bug', foreign_keys='Bug.created_by', backref='creator', lazy=True)
    bugs_assigned = db.relationship('Bug', foreign_keys='Bug.assigned_to', backref='assignee', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Project(db.Model):
    __tablename__ = 'projects'

    project_id = db.Column(db.Integer, primary_key=True)
    project_name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(32), nullable=False, default='Active') # Active, Completed, On Hold
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Relationships
    test_cases = db.relationship('TestCase', backref='project', cascade='all, delete-orphan', lazy=True)
    bugs = db.relationship('Bug', backref='project', cascade='all, delete-orphan', lazy=True)

    @property
    def formatted_id(self):
        return f"PRJ-{self.project_id:03d}"

    def __repr__(self):
        return f'<Project {self.project_name}>'


class TestCase(db.Model):
    __tablename__ = 'test_cases'

    id = db.Column(db.Integer, primary_key=True)
    custom_test_id = db.Column(db.String(32), nullable=True) # e.g., TC001
    project_id = db.Column(db.Integer, db.ForeignKey('projects.project_id'), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    module = db.Column(db.String(128), nullable=False, default='General')
    description = db.Column(db.Text, nullable=True)
    preconditions = db.Column(db.Text, nullable=True)
    test_steps = db.Column(db.Text, nullable=False)
    test_data = db.Column(db.Text, nullable=True)
    expected_result = db.Column(db.Text, nullable=False)
    actual_result = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(32), nullable=False, default='Medium') # Critical, High, Medium, Low
    status = db.Column(db.String(32), nullable=False, default='Not Executed') # Not Executed, Passed, Failed, Blocked
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # Assigned Tester
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Automated Testing Extension
    execution_type = db.Column(db.String(32), nullable=False, default='Manual') # Manual or Automated
    automation_script = db.Column(db.String(128), nullable=True) # e.g. "Valid Login Test", "Invalid Login Test"
    target_url = db.Column(db.String(256), nullable=True) # Target web URL for Selenium
    browser = db.Column(db.String(32), nullable=False, default='Chrome') # Chrome, Edge, Firefox

    # Relationships
    assigned_tester = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_test_cases', lazy=True)
    executions = db.relationship('TestExecution', backref='test_case', cascade='all, delete-orphan', lazy=True)
    bugs = db.relationship('Bug', backref='test_case', lazy=True)

    @property
    def test_id_code(self):
        if self.custom_test_id:
            return self.custom_test_id
        return f"TC-{self.id:03d}"

    def __repr__(self):
        return f'<TestCase {self.test_id_code}: {self.title} ({self.execution_type})>'


class TestExecution(db.Model):
    __tablename__ = 'test_executions'

    execution_id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('test_cases.id'), nullable=False)
    executed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    execution_date = db.Column(db.DateTime, default=datetime.utcnow)
    execution_type = db.Column(db.String(32), nullable=False, default='Manual') # Manual or Automated
    status = db.Column(db.String(32), nullable=False) # Passed, Failed, Blocked, Not Executed
    expected_result = db.Column(db.Text, nullable=True)
    actual_result = db.Column(db.Text, nullable=True)
    execution_duration = db.Column(db.Float, nullable=True) # In seconds
    error_message = db.Column(db.Text, nullable=True)
    comments = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<TestExecution {self.execution_id} for TC-{self.test_id} ({self.execution_type}): {self.status}>'


class Bug(db.Model):
    __tablename__ = 'bugs'

    bug_id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('test_cases.id'), nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.project_id'), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    description = db.Column(db.Text, nullable=True)
    steps_to_reproduce = db.Column(db.Text, nullable=True)
    expected_result = db.Column(db.Text, nullable=True)
    actual_result = db.Column(db.Text, nullable=True)
    severity = db.Column(db.String(32), nullable=False, default='Medium') # Critical, High, Medium, Low
    priority = db.Column(db.String(32), nullable=False, default='Medium') # Critical, High, Medium, Low
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(32), nullable=False, default='OPEN') # OPEN, ASSIGNED, IN PROGRESS, FIXED, RETEST, CLOSED, REOPENED
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    source = db.Column(db.String(64), nullable=False, default='Manual Testing') # Manual Testing or Automated Testing
    resolution = db.Column(db.Text, nullable=True)
    fix_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    fixed_at = db.Column(db.DateTime, nullable=True)

    @property
    def bug_code(self):
        return f"BUG-{self.bug_id:03d}"

    def __repr__(self):
        return f'<Bug {self.bug_code}: {self.title} ({self.source})>'
