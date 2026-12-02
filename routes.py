import os
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, current_app, abort
from flask_login import login_required, current_user
from models import User, Project, TestCase, TestExecution, Bug
from database import db
from auth import role_required, qa_manager_required, tester_required, fixer_required
from automation.runner import execute_automation_script
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

routes_bp = Blueprint('routes', __name__)

# --- DASHBOARD ---
@routes_bp.route('/')
@routes_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'QA Manager':
        total_projects = Project.query.count()
        total_test_cases = TestCase.query.count()
        manual_test_cases = TestCase.query.filter_by(execution_type='Manual').count()
        auto_test_cases = TestCase.query.filter_by(execution_type='Automated').count()
        passed_tests = TestCase.query.filter_by(status='Passed').count()
        failed_tests = TestCase.query.filter_by(status='Failed').count()
        pending_tests = TestCase.query.filter_by(status='Not Executed').count()
        blocked_tests = TestCase.query.filter_by(status='Blocked').count()
        total_bugs = Bug.query.count()
        open_bugs = Bug.query.filter(Bug.status.in_(['OPEN', 'ASSIGNED', 'IN PROGRESS', 'REOPENED'])).count()
        resolved_bugs = Bug.query.filter(Bug.status.in_(['FIXED', 'CLOSED'])).count()
        critical_bugs = Bug.query.filter(Bug.severity == 'Critical', Bug.status != 'CLOSED').count()

        crit_bugs = Bug.query.filter_by(severity='Critical').count()
        high_bugs = Bug.query.filter_by(severity='High').count()
        med_bugs = Bug.query.filter_by(severity='Medium').count()
        low_bugs = Bug.query.filter_by(severity='Low').count()

        recent_executions = TestExecution.query.order_by(TestExecution.execution_date.desc()).limit(5).all()
        recent_bugs = Bug.query.order_by(Bug.created_at.desc()).limit(5).all()

        executions = TestExecution.query.order_by(TestExecution.execution_date.asc()).all()

    elif current_user.role == 'Tester':
        assigned_tcs = TestCase.query.filter((TestCase.assigned_to == current_user.id) | (TestCase.created_by == current_user.id)).all()
        tc_ids = [tc.id for tc in assigned_tcs]
        proj_ids = list(set([tc.project_id for tc in assigned_tcs]))

        total_projects = len(proj_ids)
        total_test_cases = len(assigned_tcs)
        manual_test_cases = sum(1 for tc in assigned_tcs if tc.execution_type == 'Manual')
        auto_test_cases = sum(1 for tc in assigned_tcs if tc.execution_type == 'Automated')
        passed_tests = sum(1 for tc in assigned_tcs if tc.status == 'Passed')
        failed_tests = sum(1 for tc in assigned_tcs if tc.status == 'Failed')
        pending_tests = sum(1 for tc in assigned_tcs if tc.status == 'Not Executed')
        blocked_tests = sum(1 for tc in assigned_tcs if tc.status == 'Blocked')

        recent_executions = TestExecution.query.filter_by(executed_by=current_user.id).order_by(TestExecution.execution_date.desc()).limit(5).all()
        recent_bugs = Bug.query.filter_by(created_by=current_user.id).order_by(Bug.created_at.desc()).limit(5).all()
        total_bugs = Bug.query.filter_by(created_by=current_user.id).count()
        open_bugs = Bug.query.filter(Bug.created_by == current_user.id, Bug.status.in_(['OPEN', 'ASSIGNED', 'IN PROGRESS', 'REOPENED'])).count()
        resolved_bugs = Bug.query.filter(Bug.created_by == current_user.id, Bug.status.in_(['FIXED', 'CLOSED'])).count()
        critical_bugs = Bug.query.filter(Bug.created_by == current_user.id, Bug.severity == 'Critical', Bug.status != 'CLOSED').count()

        crit_bugs = Bug.query.filter_by(created_by=current_user.id, severity='Critical').count()
        high_bugs = Bug.query.filter_by(created_by=current_user.id, severity='High').count()
        med_bugs = Bug.query.filter_by(created_by=current_user.id, severity='Medium').count()
        low_bugs = Bug.query.filter_by(created_by=current_user.id, severity='Low').count()

        executions = TestExecution.query.filter_by(executed_by=current_user.id).order_by(TestExecution.execution_date.asc()).all()

    elif current_user.role == 'Bug Fixer':
        assigned_bugs_list = Bug.query.filter_by(assigned_to=current_user.id).all()
        total_projects = len(list(set([b.project_id for b in assigned_bugs_list])))
        total_test_cases = 0
        manual_test_cases = 0
        auto_test_cases = 0
        passed_tests = 0
        failed_tests = 0
        pending_tests = 0
        blocked_tests = 0
        total_bugs = len(assigned_bugs_list)
        open_bugs = sum(1 for b in assigned_bugs_list if b.status in ['OPEN', 'ASSIGNED', 'IN PROGRESS', 'REOPENED'])
        resolved_bugs = sum(1 for b in assigned_bugs_list if b.status in ['FIXED', 'CLOSED'])
        critical_bugs = sum(1 for b in assigned_bugs_list if b.severity == 'Critical' and b.status != 'CLOSED')

        crit_bugs = sum(1 for b in assigned_bugs_list if b.severity == 'Critical')
        high_bugs = sum(1 for b in assigned_bugs_list if b.severity == 'High')
        med_bugs = sum(1 for b in assigned_bugs_list if b.severity == 'Medium')
        low_bugs = sum(1 for b in assigned_bugs_list if b.severity == 'Low')

        recent_executions = []
        recent_bugs = assigned_bugs_list[:5]
        executions = []

    trend_data = {}
    for ex in executions:
        date_str = ex.execution_date.strftime('%Y-%m-%d')
        trend_data[date_str] = trend_data.get(date_str, 0) + 1

    trend_dates = list(trend_data.keys())
    trend_counts = list(trend_data.values())

    return render_template('dashboard.html',
                           total_projects=total_projects,
                           total_test_cases=total_test_cases,
                           manual_test_cases=manual_test_cases,
                           auto_test_cases=auto_test_cases,
                           passed_tests=passed_tests,
                           failed_tests=failed_tests,
                           pending_tests=pending_tests,
                           blocked_tests=blocked_tests,
                           total_bugs=total_bugs,
                           open_bugs=open_bugs,
                           resolved_bugs=resolved_bugs,
                           critical_bugs=critical_bugs,
                           recent_executions=recent_executions,
                           recent_bugs=recent_bugs,
                           pass_fail_data=[passed_tests, failed_tests, blocked_tests, pending_tests],
                           execution_type_data=[manual_test_cases, auto_test_cases],
                           bug_severity_data=[crit_bugs, high_bugs, med_bugs, low_bugs],
                           trend_dates=trend_dates,
                           trend_counts=trend_counts)


# --- ANALYTICS (QA MANAGER ONLY) ---
@routes_bp.route('/analytics')
@qa_manager_required
def analytics():
    passed = TestCase.query.filter_by(status='Passed').count()
    failed = TestCase.query.filter_by(status='Failed').count()
    blocked = TestCase.query.filter_by(status='Blocked').count()
    pending = TestCase.query.filter_by(status='Not Executed').count()

    manual_count = TestCase.query.filter_by(execution_type='Manual').count()
    auto_count = TestCase.query.filter_by(execution_type='Automated').count()

    crit_bugs = Bug.query.filter_by(severity='Critical').count()
    high_bugs = Bug.query.filter_by(severity='High').count()
    med_bugs = Bug.query.filter_by(severity='Medium').count()
    low_bugs = Bug.query.filter_by(severity='Low').count()

    executions = TestExecution.query.order_by(TestExecution.execution_date.asc()).all()
    trend_data = {}
    for ex in executions:
        date_str = ex.execution_date.strftime('%Y-%m-%d')
        trend_data[date_str] = trend_data.get(date_str, 0) + 1

    trend_dates = list(trend_data.keys())
    trend_counts = list(trend_data.values())

    return render_template('analytics.html',
                           pass_fail_data=[passed, failed, blocked, pending],
                           execution_type_data=[manual_count, auto_count],
                           bug_severity_data=[crit_bugs, high_bugs, med_bugs, low_bugs],
                           trend_dates=trend_dates,
                           trend_counts=trend_counts)


# --- AUTOMATION TESTING DASHBOARD ---
@routes_bp.route('/automation')
@role_required('QA Manager', 'Tester')
def automation_dashboard():
    if current_user.role == 'QA Manager':
        auto_testcases = TestCase.query.filter_by(execution_type='Automated').order_by(TestCase.id.desc()).all()
        auto_executions = TestExecution.query.filter_by(execution_type='Automated').all()
    else:
        auto_testcases = TestCase.query.filter(
            TestCase.execution_type == 'Automated',
            (TestCase.assigned_to == current_user.id) | (TestCase.created_by == current_user.id)
        ).order_by(TestCase.id.desc()).all()
        auto_executions = TestExecution.query.filter(
            TestExecution.execution_type == 'Automated',
            TestExecution.executed_by == current_user.id
        ).all()

    total_auto = len(auto_testcases)
    passed_auto = sum(1 for tc in auto_testcases if tc.status == 'Passed')
    failed_auto = sum(1 for tc in auto_testcases if tc.status == 'Failed')
    pending_auto = sum(1 for tc in auto_testcases if tc.status == 'Not Executed')

    durations = [ex.execution_duration for ex in auto_executions if ex.execution_duration is not None]
    avg_duration = round(sum(durations) / len(durations), 2) if durations else 0.0

    return render_template('automation.html',
                           auto_testcases=auto_testcases,
                           total_auto=total_auto,
                           passed_auto=passed_auto,
                           failed_auto=failed_auto,
                           pending_auto=pending_auto,
                           avg_duration=avg_duration)


# --- PROJECT MANAGEMENT ---
@routes_bp.route('/projects')
@role_required('QA Manager', 'Tester')
def projects():
    if current_user.role == 'QA Manager':
        all_projects = Project.query.order_by(Project.created_date.desc()).all()
    else:
        assigned_tcs = TestCase.query.filter((TestCase.assigned_to == current_user.id) | (TestCase.created_by == current_user.id)).all()
        proj_ids = list(set([tc.project_id for tc in assigned_tcs]))
        all_projects = Project.query.filter(Project.project_id.in_(proj_ids)).order_by(Project.created_date.desc()).all()

    return render_template('projects.html', projects=all_projects)


@routes_bp.route('/projects/create', methods=['POST'])
@qa_manager_required
def create_project():
    name = request.form.get('project_name', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'Active')

    if not name:
        flash('✕ Project name is required.', 'danger')
        return redirect(url_for('routes.projects'))

    project = Project(
        project_name=name,
        description=description,
        status=status,
        created_by=current_user.id
    )
    db.session.add(project)
    db.session.commit()
    flash(f'✓ Project "{name}" created successfully.', 'success')
    return redirect(url_for('routes.projects'))


@routes_bp.route('/projects/<int:project_id>')
@role_required('QA Manager', 'Tester')
def project_details(project_id):
    project = Project.query.get_or_404(project_id)

    if current_user.role == 'Tester':
        user_tcs = TestCase.query.filter_by(project_id=project_id).filter(
            (TestCase.assigned_to == current_user.id) | (TestCase.created_by == current_user.id)
        ).all()
        if not user_tcs:
            return render_template('403.html'), 403
        test_cases = user_tcs
        bugs = Bug.query.filter_by(project_id=project_id, created_by=current_user.id).all()
    else:
        test_cases = TestCase.query.filter_by(project_id=project_id).all()
        bugs = Bug.query.filter_by(project_id=project_id).all()

    modules = list(set([tc.module for tc in test_cases if tc.module]))

    passed = sum(1 for tc in test_cases if tc.status == 'Passed')
    failed = sum(1 for tc in test_cases if tc.status == 'Failed')
    blocked = sum(1 for tc in test_cases if tc.status == 'Blocked')
    total = len(test_cases)
    pass_rate = round((passed / total * 100), 1) if total > 0 else 0.0

    return render_template('project_details.html',
                           project=project,
                           test_cases=test_cases,
                           bugs=bugs,
                           modules=modules,
                           passed=passed,
                           failed=failed,
                           blocked=blocked,
                           total=total,
                           pass_rate=pass_rate)


@routes_bp.route('/projects/<int:project_id>/edit', methods=['POST'])
@qa_manager_required
def edit_project(project_id):
    project = Project.query.get_or_404(project_id)
    name = request.form.get('project_name', '').strip()
    description = request.form.get('description', '').strip()
    status = request.form.get('status', 'Active')

    if not name:
        flash('✕ Project name cannot be empty.', 'danger')
        return redirect(url_for('routes.project_details', project_id=project_id))

    project.project_name = name
    project.description = description
    project.status = status
    db.session.commit()

    flash(f'✓ Project "{name}" updated successfully.', 'success')
    return redirect(url_for('routes.project_details', project_id=project_id))


@routes_bp.route('/projects/<int:project_id>/delete', methods=['POST'])
@qa_manager_required
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    name = project.project_name
    db.session.delete(project)
    db.session.commit()
    flash(f'✓ Project "{name}" and all associated test cases deleted successfully.', 'success')
    return redirect(url_for('routes.projects'))


# --- TEST CASE MANAGEMENT ---
@routes_bp.route('/testcases')
@role_required('QA Manager', 'Tester')
def testcases():
    search = request.args.get('search', '').strip()
    project_id = request.args.get('project_id', type=int)
    priority = request.args.get('priority', '').strip()
    status = request.args.get('status', '').strip()
    module = request.args.get('module', '').strip()
    execution_type = request.args.get('execution_type', '').strip()

    query = TestCase.query

    if current_user.role == 'Tester':
        query = query.filter((TestCase.assigned_to == current_user.id) | (TestCase.created_by == current_user.id))

    if search:
        query = query.filter(
            (TestCase.title.ilike(f'%{search}%')) |
            (TestCase.custom_test_id.ilike(f'%{search}%')) |
            (TestCase.module.ilike(f'%{search}%'))
        )
    if project_id:
        query = query.filter_by(project_id=project_id)
    if priority:
        query = query.filter_by(priority=priority)
    if status:
        query = query.filter_by(status=status)
    if module:
        query = query.filter_by(module=module)
    if execution_type:
        query = query.filter_by(execution_type=execution_type)

    all_testcases = query.order_by(TestCase.id.desc()).all()
    all_projects = Project.query.all()
    all_modules = [m[0] for m in db.session.query(TestCase.module).distinct().all() if m[0]]

    return render_template('testcases.html',
                           testcases=all_testcases,
                           projects=all_projects,
                           modules=all_modules,
                           search=search,
                           selected_project=project_id,
                           selected_priority=priority,
                           selected_status=status,
                           selected_module=module,
                           selected_execution_type=execution_type)


@routes_bp.route('/testcases/new', methods=['GET', 'POST'])
@qa_manager_required
def new_testcase():
    if request.method == 'POST':
        project_id = request.form.get('project_id', type=int)
        custom_id = request.form.get('custom_test_id', '').strip()
        title = request.form.get('title', '').strip()
        module = request.form.get('module', 'General').strip()
        description = request.form.get('description', '').strip()
        preconditions = request.form.get('preconditions', '').strip()
        test_steps = request.form.get('test_steps', '').strip()
        test_data = request.form.get('test_data', '').strip()
        expected_result = request.form.get('expected_result', '').strip()
        priority = request.form.get('priority', 'Medium')
        assigned_to = request.form.get('assigned_to', type=int)

        execution_type = request.form.get('execution_type', 'Manual')
        automation_script = request.form.get('automation_script', '').strip()
        target_url = request.form.get('target_url', '').strip()
        browser = request.form.get('browser', 'Chrome')

        if not project_id or not title or not test_steps or not expected_result:
            flash('⚠ Project, Title, Test Steps, and Expected Result are required.', 'danger')
            all_projects = Project.query.all()
            testers = User.query.filter_by(role='Tester').all()
            return render_template('testcase_form.html', projects=all_projects, testers=testers, testcase=None)

        tc = TestCase(
            project_id=project_id,
            custom_test_id=custom_id if custom_id else None,
            title=title,
            module=module if module else 'General',
            description=description,
            preconditions=preconditions,
            test_steps=test_steps,
            test_data=test_data,
            expected_result=expected_result,
            priority=priority,
            assigned_to=assigned_to if assigned_to else None,
            execution_type=execution_type,
            automation_script=automation_script if execution_type == 'Automated' else None,
            target_url=target_url if execution_type == 'Automated' else None,
            browser=browser,
            status='Not Executed',
            created_by=current_user.id
        )
        db.session.add(tc)
        db.session.commit()

        flash(f'✓ Test Case "{tc.test_id_code}" ({tc.execution_type}) created successfully.', 'success')
        return redirect(url_for('routes.testcases'))

    all_projects = Project.query.all()
    testers = User.query.filter_by(role='Tester').all()
    selected_project = request.args.get('project_id', type=int)
    return render_template('testcase_form.html', projects=all_projects, testers=testers, testcase=None, selected_project=selected_project)


@routes_bp.route('/testcases/<int:tc_id>/edit', methods=['GET', 'POST'])
@qa_manager_required
def edit_testcase(tc_id):
    tc = TestCase.query.get_or_404(tc_id)
    if request.method == 'POST':
        tc.project_id = request.form.get('project_id', type=int)
        tc.custom_test_id = request.form.get('custom_test_id', '').strip() or None
        tc.title = request.form.get('title', '').strip()
        tc.module = request.form.get('module', 'General').strip()
        tc.description = request.form.get('description', '').strip()
        tc.preconditions = request.form.get('preconditions', '').strip()
        tc.test_steps = request.form.get('test_steps', '').strip()
        tc.test_data = request.form.get('test_data', '').strip()
        tc.expected_result = request.form.get('expected_result', '').strip()
        tc.priority = request.form.get('priority', 'Medium')
        tc.assigned_to = request.form.get('assigned_to', type=int) or None
        tc.execution_type = request.form.get('execution_type', 'Manual')
        tc.automation_script = request.form.get('automation_script', '').strip() or None
        tc.target_url = request.form.get('target_url', '').strip() or None
        tc.browser = request.form.get('browser', 'Chrome')
        tc.status = request.form.get('status', tc.status)

        if not tc.project_id or not tc.title or not tc.test_steps or not tc.expected_result:
            flash('⚠ Project, Title, Test Steps, and Expected Result are required.', 'danger')
            all_projects = Project.query.all()
            testers = User.query.filter_by(role='Tester').all()
            return render_template('testcase_form.html', projects=all_projects, testers=testers, testcase=tc)

        db.session.commit()
        flash(f'✓ Test Case "{tc.test_id_code}" updated successfully.', 'success')
        return redirect(url_for('routes.testcases'))

    all_projects = Project.query.all()
    testers = User.query.filter_by(role='Tester').all()
    return render_template('testcase_form.html', projects=all_projects, testers=testers, testcase=tc)


@routes_bp.route('/testcases/<int:tc_id>/delete', methods=['POST'])
@qa_manager_required
def delete_testcase(tc_id):
    tc = TestCase.query.get_or_404(tc_id)
    code = tc.test_id_code
    db.session.delete(tc)
    db.session.commit()
    flash(f'✓ Test Case "{code}" deleted successfully.', 'success')
    return redirect(url_for('routes.testcases'))


# --- TEST EXECUTION (MANUAL & AUTOMATED) ---
@routes_bp.route('/execute/<int:tc_id>', methods=['GET', 'POST'])
@role_required('QA Manager', 'Tester')
def execute_testcase(tc_id):
    tc = TestCase.query.get_or_404(tc_id)

    # Scoping check for Tester
    if current_user.role == 'Tester' and tc.assigned_to and tc.assigned_to != current_user.id and tc.created_by != current_user.id:
        return render_template('403.html'), 403

    if request.method == 'POST':
        exec_status = request.form.get('status')
        actual_result = request.form.get('actual_result', '').strip()
        comments = request.form.get('comments', '').strip()

        if exec_status not in ['Passed', 'Failed', 'Blocked', 'Not Executed']:
            flash('✕ Invalid execution status selected.', 'danger')
            return redirect(url_for('routes.execute_testcase', tc_id=tc_id))

        tc.status = exec_status
        tc.actual_result = actual_result

        execution = TestExecution(
            test_id=tc.id,
            executed_by=current_user.id,
            execution_date=datetime.utcnow(),
            execution_type='Manual',
            status=exec_status,
            expected_result=tc.expected_result,
            actual_result=actual_result,
            comments=comments
        )
        db.session.add(execution)
        db.session.commit()

        icon_prefix = '✓' if exec_status == 'Passed' else ('✕' if exec_status == 'Failed' else '⚠')
        flash(f'{icon_prefix} Manual execution recorded for {tc.test_id_code}: Result = {exec_status}.', 'success' if exec_status == 'Passed' else 'warning')

        if exec_status == 'Failed':
            return render_template('execute.html', testcase=tc, prompt_bug=True, last_execution=execution)

        return redirect(url_for('routes.testcases'))

    history = TestExecution.query.filter_by(test_id=tc.id).order_by(TestExecution.execution_date.desc()).all()
    return render_template('execute.html', testcase=tc, prompt_bug=False, history=history)


@routes_bp.route('/execute_automated/<int:tc_id>', methods=['POST'])
@role_required('QA Manager', 'Tester')
def execute_automated_testcase(tc_id):
    tc = TestCase.query.get_or_404(tc_id)

    if current_user.role == 'Tester' and tc.assigned_to and tc.assigned_to != current_user.id and tc.created_by != current_user.id:
        return render_template('403.html'), 403

    if tc.execution_type != 'Automated':
        flash(f'⚠ Test case {tc.test_id_code} is configured for Manual execution.', 'warning')
        return redirect(url_for('routes.execute_testcase', tc_id=tc.id))

    script_name = tc.automation_script or "Valid Login Test"
    target_url = tc.target_url or "http://127.0.0.1:5000/demo-login"
    browser = tc.browser or "Chrome"

    # Invoke Selenium Runner
    status, actual_result, duration, error_msg = execute_automation_script(script_name, target_url, browser)

    tc.status = status
    tc.actual_result = actual_result

    execution = TestExecution(
        test_id=tc.id,
        executed_by=current_user.id,
        execution_date=datetime.utcnow(),
        execution_type='Automated',
        status=status,
        expected_result=tc.expected_result,
        actual_result=actual_result,
        execution_duration=duration,
        error_message=error_msg,
        comments=f"Selenium automated execution on browser {browser} against {target_url}."
    )
    db.session.add(execution)
    db.session.commit()

    if status == 'Passed':
        flash(f'✓ Automated Selenium test {tc.test_id_code} passed in {duration}s!', 'success')
        return redirect(url_for('routes.automation_dashboard'))
    else:
        flash(f'✕ Automated Selenium test {tc.test_id_code} failed in {duration}s.', 'danger')
        return render_template('execute.html', testcase=tc, prompt_bug=True, last_execution=execution)


@routes_bp.route('/executions')
@role_required('QA Manager', 'Tester')
def execution_history():
    if current_user.role == 'QA Manager':
        executions = TestExecution.query.order_by(TestExecution.execution_date.desc()).all()
    else:
        executions = TestExecution.query.filter_by(executed_by=current_user.id).order_by(TestExecution.execution_date.desc()).all()

    return render_template('execution_history.html', executions=executions)


# --- BUG TRACKING ---
@routes_bp.route('/bugs')
@role_required('QA Manager', 'Tester')
def bugs():
    severity = request.args.get('severity', '').strip()
    status = request.args.get('status', '').strip()
    project_id = request.args.get('project_id', type=int)
    source = request.args.get('source', '').strip()

    query = Bug.query

    if current_user.role == 'Tester':
        query = query.filter_by(created_by=current_user.id)

    if severity:
        query = query.filter_by(severity=severity)
    if status:
        query = query.filter_by(status=status)
    if project_id:
        query = query.filter_by(project_id=project_id)
    if source:
        query = query.filter_by(source=source)

    all_bugs = query.order_by(Bug.created_at.desc()).all()
    all_projects = Project.query.all()
    fixers = User.query.filter_by(role='Bug Fixer').all()

    return render_template('bugs.html',
                           bugs=all_bugs,
                           projects=all_projects,
                           fixers=fixers,
                           selected_severity=severity,
                           selected_status=status,
                           selected_project=project_id,
                           selected_source=source)


@routes_bp.route('/bugs/new', methods=['GET', 'POST'])
@role_required('QA Manager', 'Tester')
def new_bug():
    test_id = request.args.get('test_id', type=int)
    prefilled_tc = TestCase.query.get(test_id) if test_id else None

    if request.method == 'POST':
        project_id = request.form.get('project_id', type=int)
        tc_id_val = request.form.get('test_id', type=int)
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        steps = request.form.get('steps_to_reproduce', '').strip()
        expected = request.form.get('expected_result', '').strip()
        actual = request.form.get('actual_result', '').strip()
        severity = request.form.get('severity', 'Medium')
        priority = request.form.get('priority', 'Medium')
        assigned_to = request.form.get('assigned_to', type=int)
        source = request.form.get('source', 'Manual Testing')

        if not project_id or not title:
            flash('⚠ Project and Title are required.', 'danger')
            all_projects = Project.query.all()
            fixers = User.query.filter_by(role='Bug Fixer').all()
            return render_template('bug_form.html', projects=all_projects, fixers=fixers, prefilled_tc=prefilled_tc)

        bug_status = 'ASSIGNED' if assigned_to else 'OPEN'

        bug = Bug(
            project_id=project_id,
            test_id=tc_id_val if tc_id_val else None,
            title=title,
            description=description,
            steps_to_reproduce=steps,
            expected_result=expected,
            actual_result=actual,
            severity=severity,
            priority=priority,
            assigned_to=assigned_to if assigned_to else None,
            status=bug_status,
            source=source,
            created_by=current_user.id
        )
        db.session.add(bug)
        db.session.commit()

        flash(f'✓ Defect report "{bug.bug_code}" ({source}) created successfully.', 'success')
        return redirect(url_for('routes.bugs'))

    all_projects = Project.query.all()
    fixers = User.query.filter_by(role='Bug Fixer').all()
    return render_template('bug_form.html', projects=all_projects, fixers=fixers, prefilled_tc=prefilled_tc)


@routes_bp.route('/bugs/<int:bug_id>')
@login_required
def bug_details(bug_id):
    bug = Bug.query.get_or_404(bug_id)

    # Scoping check
    if current_user.role == 'Tester' and bug.created_by != current_user.id:
        return render_template('403.html'), 403
    elif current_user.role == 'Bug Fixer' and bug.assigned_to != current_user.id:
        return render_template('403.html'), 403

    can_manage_bug = (current_user.role in ['QA Manager', 'Bug Fixer']) or (current_user.role == 'Tester' and bug.created_by == current_user.id)
    fixers = User.query.filter_by(role='Bug Fixer').all()
    return render_template('bug_details.html', bug=bug, fixers=fixers, can_manage_bug=can_manage_bug)


@routes_bp.route('/bugs/<int:bug_id>/update_status', methods=['POST'])
@login_required
def update_bug_status(bug_id):
    bug = Bug.query.get_or_404(bug_id)
    new_status = request.form.get('status')
    assigned_to = request.form.get('assigned_to', type=int)
    fix_notes = request.form.get('fix_notes', '').strip()
    resolution = request.form.get('resolution', '').strip()

    if current_user.role == 'Bug Fixer':
        if bug.assigned_to != current_user.id:
            return render_template('403.html'), 403
        if new_status not in ['IN PROGRESS', 'FIXED']:
            flash('⚠ Bug Fixers can only transition status to IN PROGRESS or FIXED.', 'warning')
            return redirect(url_for('routes.bug_details', bug_id=bug_id))

    elif current_user.role == 'Tester':
        if bug.created_by != current_user.id:
            return render_template('403.html'), 403
        if new_status not in ['CLOSED', 'REOPENED']:
            flash('⚠ Testers can only transition status to CLOSED or REOPENED during retesting.', 'warning')
            return redirect(url_for('routes.bug_details', bug_id=bug_id))

    valid_statuses = ['OPEN', 'ASSIGNED', 'IN PROGRESS', 'FIXED', 'RETEST', 'CLOSED', 'REOPENED']
    if new_status and new_status in valid_statuses:
        bug.status = new_status
        if new_status == 'FIXED':
            bug.fixed_at = datetime.utcnow()

    if current_user.role == 'QA Manager' and assigned_to is not None:
        bug.assigned_to = assigned_to if assigned_to > 0 else None
        if bug.status == 'OPEN' and bug.assigned_to:
            bug.status = 'ASSIGNED'

    if fix_notes:
        bug.fix_notes = fix_notes
    if resolution:
        bug.resolution = resolution

    db.session.commit()
    flash(f'✓ Defect {bug.bug_code} updated to status "{bug.status}".', 'success')
    return redirect(request.referrer or url_for('routes.bug_details', bug_id=bug_id))


# --- BUG FIXER WORKFLOW ---
@routes_bp.route('/bug_fixer')
@role_required('Bug Fixer', 'QA Manager')
def bug_fixer_dashboard():
    if current_user.role == 'QA Manager':
        assigned_bugs = Bug.query.filter(Bug.status.in_(['ASSIGNED', 'IN PROGRESS', 'REOPENED', 'OPEN'])).order_by(Bug.created_at.desc()).all()
    else:
        assigned_bugs = Bug.query.filter_by(assigned_to=current_user.id).order_by(Bug.created_at.desc()).all()

    return render_template('bug_fixer.html', bugs=assigned_bugs)


# --- REPORTS & PDF EXPORT (QA MANAGER ONLY) ---
@routes_bp.route('/reports')
@qa_manager_required
def reports():
    all_projects = Project.query.all()
    project_id = request.args.get('project_id', type=int)

    if project_id:
        selected_project = Project.query.get(project_id)
        test_cases = TestCase.query.filter_by(project_id=project_id).all()
        bugs = Bug.query.filter_by(project_id=project_id).all()
    else:
        selected_project = None
        test_cases = TestCase.query.all()
        bugs = Bug.query.all()

    # Manual Metrics
    manual_tcs = [tc for tc in test_cases if tc.execution_type == 'Manual']
    total_manual = len(manual_tcs)
    passed_manual = sum(1 for tc in manual_tcs if tc.status == 'Passed')
    failed_manual = sum(1 for tc in manual_tcs if tc.status == 'Failed')
    manual_pass_rate = round((passed_manual / total_manual * 100), 1) if total_manual > 0 else 0.0

    # Automated Metrics
    auto_tcs = [tc for tc in test_cases if tc.execution_type == 'Automated']
    total_auto = len(auto_tcs)
    passed_auto = sum(1 for tc in auto_tcs if tc.status == 'Passed')
    failed_auto = sum(1 for tc in auto_tcs if tc.status == 'Failed')
    auto_pass_rate = round((passed_auto / total_auto * 100), 1) if total_auto > 0 else 0.0

    total_bugs = len(bugs)
    open_bugs = sum(1 for b in bugs if b.status in ['OPEN', 'ASSIGNED', 'IN PROGRESS', 'REOPENED'])
    fixed_bugs = sum(1 for b in bugs if b.status == 'FIXED')
    closed_bugs = sum(1 for b in bugs if b.status == 'CLOSED')

    return render_template('reports.html',
                           projects=all_projects,
                           selected_project=selected_project,
                           test_cases=test_cases,
                           bugs=bugs,
                           total_manual=total_manual,
                           passed_manual=passed_manual,
                           failed_manual=failed_manual,
                           manual_pass_rate=manual_pass_rate,
                           total_auto=total_auto,
                           passed_auto=passed_auto,
                           failed_auto=failed_auto,
                           auto_pass_rate=auto_pass_rate,
                           total_bugs=total_bugs,
                           open_bugs=open_bugs,
                           fixed_bugs=fixed_bugs,
                           closed_bugs=closed_bugs)


@routes_bp.route('/reports/export_pdf')
@qa_manager_required
def export_pdf():
    project_id = request.args.get('project_id', type=int)
    if project_id:
        proj = Project.query.get(project_id)
        proj_name = proj.project_name
        test_cases = TestCase.query.filter_by(project_id=project_id).all()
        bugs = Bug.query.filter_by(project_id=project_id).all()
    else:
        proj_name = "All Projects System-Wide"
        test_cases = TestCase.query.all()
        bugs = Bug.query.all()

    filename = f"QA_Quality_Report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(current_app.config['REPORTS_DIR'], filename)

    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontSize=22, leading=26, textColor=colors.HexColor('#0f172a'))
    subtitle_style = ParagraphStyle('DocSubtitle', parent=styles['Normal'], fontSize=11, textColor=colors.HexColor('#64748b'), spaceAfter=15)

    story = []
    story.append(Paragraph("Software Testing and Automation Dashboard — Quality Report", title_style))
    story.append(Paragraph(f"Target Scope: {proj_name} | Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')} by {current_user.username}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceAfter=15))

    # Metrics Summary Table
    manual_tcs = [tc for tc in test_cases if tc.execution_type == 'Manual']
    auto_tcs = [tc for tc in test_cases if tc.execution_type == 'Automated']

    m_pass = sum(1 for tc in manual_tcs if tc.status == 'Passed')
    m_fail = sum(1 for tc in manual_tcs if tc.status == 'Failed')
    m_rate = round((m_pass / len(manual_tcs) * 100), 1) if manual_tcs else 0.0

    a_pass = sum(1 for tc in auto_tcs if tc.status == 'Passed')
    a_fail = sum(1 for tc in auto_tcs if tc.status == 'Failed')
    a_rate = round((a_pass / len(auto_tcs) * 100), 1) if auto_tcs else 0.0

    kpi_data = [
        ['Test Category', 'Total Count', 'Passed', 'Failed', 'Pass Rate (%)'],
        ['Manual Testing', str(len(manual_tcs)), str(m_pass), str(m_fail), f"{m_rate}%"],
        ['Automated Selenium', str(len(auto_tcs)), str(a_pass), str(a_fail), f"{a_rate}%"],
        ['Total Defects Logged', str(len(bugs)), '-', '-', '-']
    ]
    t_kpi = Table(kpi_data, colWidths=[130, 80, 80, 80, 110])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 20))

    # Test Suite Matrix
    story.append(Paragraph("<b>Test Case Execution Matrix</b>", styles['Heading2']))
    story.append(Spacer(1, 8))
    tc_table_data = [['Test ID', 'Type', 'Title', 'Module', 'Status']]
    for tc in test_cases:
        tc_table_data.append([
            tc.test_id_code,
            tc.execution_type,
            Paragraph(tc.title[:40], styles['Normal']),
            tc.module or 'General',
            tc.status
        ])

    if len(tc_table_data) > 1:
        t_tc = Table(tc_table_data, colWidths=[60, 75, 185, 80, 80])
        t_tc.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#334155')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
        ]))
        story.append(t_tc)

    doc.build(story)
    return send_file(filepath, as_attachment=True, download_name=filename)


# --- USER MANAGEMENT (QA MANAGER ONLY) ---
@routes_bp.route('/users')
@qa_manager_required
def users():
    all_users = User.query.order_by(User.id.asc()).all()
    return render_template('users.html', users=all_users)


@routes_bp.route('/users/create', methods=['POST'])
@qa_manager_required
def create_user():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    role = request.form.get('role', 'Tester')

    if not username or not password:
        flash('✕ Username and password are required.', 'danger')
        return redirect(url_for('routes.users'))

    if User.query.filter_by(username=username).first():
        flash(f'✕ User "{username}" already exists.', 'danger')
        return redirect(url_for('routes.users'))

    u = User(username=username, role=role)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()

    flash(f'✓ User "{username}" ({role}) created successfully.', 'success')
    return redirect(url_for('routes.users'))