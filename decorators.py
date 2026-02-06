from functools import wraps
from flask import abort
from flask_login import current_user


def role_required(*roles):
    """
    Декоратор для проверки роли пользователя.

    Использование:
        @role_required('admin')
        @role_required('student', 'cook')

    Проверяет:
    1. Пользователь аутентифицирован
    2. Пользователь одобрен (is_approved=True)
    3. Роль пользователя входит в список разрешенных ролей
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Проверка аутентификации
            if not current_user.is_authenticated:
                abort(401)  # Unauthorized

            # Проверка одобрения пользователя
            if not current_user.is_approved:
                abort(403)  # Forbidden - not approved

            # Проверка роли
            if current_user.role not in roles:
                abort(403)  # Forbidden - wrong role

            return f(*args, **kwargs)
        return decorated_function
    return decorator
