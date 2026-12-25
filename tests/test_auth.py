from app.extensions import db
from app.models import Student, User


def test_login_rejects_bad_password(client, app):
    with app.app_context():
        user = User(username="teacher", role="teacher")
        user.set_password("correct")
        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/auth/login",
        data={"username": "teacher", "password": "wrong"},
        follow_redirects=True,
    )
    assert b"Invalid username or password" in response.data


def test_login_accepts_valid_user(client, app):
    with app.app_context():
        user = User(username="teacher", role="teacher")
        user.set_password("correct")
        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/auth/login",
        data={"username": "teacher", "password": "correct"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Log out" in response.data


def test_student_signup_requires_matching_roster_email(client, app):
    with app.app_context():
        db.session.add(Student(name_en="Student", name_ar="طالب", kosen_id="123", email="student@example.com"))
        db.session.commit()

    response = client.post(
        "/auth/student/signup",
        data={"kosen_id": "123", "email": "wrong@example.com", "password": "password123", "confirm_password": "password123"},
    )

    assert response.status_code == 400
    assert b"email does not match" in response.data


def test_student_signup_and_login(client, app):
    with app.app_context():
        db.session.add(Student(name_en="Student", name_ar="طالب", kosen_id="123", email="student@example.com"))
        db.session.commit()

    response = client.post(
        "/auth/student/signup",
        data={"kosen_id": "123", "email": "student@example.com", "password": "password123", "confirm_password": "password123"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Please log in" in response.data

    response = client.post(
        "/auth/student/login",
        data={"kosen_id": "123", "password": "password123"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    with client.session_transaction() as session:
        assert session["student_id"] == 1


def test_student_password_reset_token_resets_password(client, app):
    from app.auth.routes import _password_reset_serializer

    with app.app_context():
        student = Student(name_en="Student", name_ar="طالب", kosen_id="123", email="student@example.com")
        student.set_password("old-password")
        db.session.add(student)
        db.session.commit()
        student_id = student.id
        token = _password_reset_serializer().dumps(student_id)

    response = client.post(
        f"/auth/reset-password/{token}",
        data={"password": "new-password", "confirm_password": "new-password"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Password updated" in response.data
    with app.app_context():
        student = db.session.get(Student, student_id)
        assert student.check_password("new-password")
