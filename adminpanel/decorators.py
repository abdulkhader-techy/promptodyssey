from django.contrib.auth.decorators import user_passes_test

def admin_required(view_func):
    """
    Allows access only to authenticated staff users (admins)
    """
    return user_passes_test(
        lambda u: u.is_authenticated and u.is_staff
    )(view_func)
