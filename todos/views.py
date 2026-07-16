from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from .models import Todo

def todo_list(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        if title:
            Todo.objects.create(title=title)
        return redirect('todos:todo_list')

    todos = Todo.objects.all()
    total_count = todos.count()
    completed_count = todos.filter(completed=True).count()
    pending_count = total_count - completed_count
    
    success_rate = 0
    if total_count > 0:
        success_rate = int((completed_count / total_count) * 100)

    context = {
        'todos': todos,
        'total_count': total_count,
        'completed_count': completed_count,
        'pending_count': pending_count,
        'success_rate': success_rate,
    }
    return render(request, 'todos/index.html', context)

@require_POST
def todo_toggle(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    todo.completed = not todo.completed
    todo.save()
    next_url = request.POST.get('next')
    if next_url == 'dashboard':
        return redirect('todos:admin_dashboard')
    return redirect('todos:todo_list')

@require_POST
def todo_delete(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    todo.delete()
    next_url = request.POST.get('next')
    if next_url == 'dashboard':
        return redirect('todos:admin_dashboard')
    return redirect('todos:todo_list')

@staff_member_required(login_url='admin:login')
def admin_dashboard(request):
    search_query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()

    todos = Todo.objects.all()

    if search_query:
        todos = todos.filter(title__icontains=search_query)

    if status_filter == 'completed':
        todos = todos.filter(completed=True)
    elif status_filter == 'pending':
        todos = todos.filter(completed=False)

    all_todos = Todo.objects.all()
    total_count = all_todos.count()
    completed_count = all_todos.filter(completed=True).count()
    pending_count = total_count - completed_count
    
    success_rate = 0
    if total_count > 0:
        success_rate = int((completed_count / total_count) * 100)

    # Paginate list (5 items per page)
    from django.core.paginator import Paginator
    paginator = Paginator(todos, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'todos': page_obj,  # reference page_obj for ease of loop execution
        'total_count': total_count,
        'completed_count': completed_count,
        'pending_count': pending_count,
        'success_rate': success_rate,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'todos/dashboard.html', context)

@require_POST
@staff_member_required(login_url='admin:login')
def todo_edit(request, todo_id):
    todo = get_object_or_404(Todo, id=todo_id)
    title = request.POST.get('title', '').strip()
    if title:
        todo.title = title
        todo.save()
    return redirect('todos:admin_dashboard')

@user_passes_test(lambda u: u.is_superuser, login_url='admin:login')
def admin_users(request):
    error_message = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        role = request.POST.get('role', 'staff')
        
        if not username or not password:
            error_message = "Username and password are required."
        elif User.objects.filter(username=username).exists():
            error_message = "Username already exists."
        else:
            try:
                if role == 'superuser':
                    User.objects.create_superuser(username=username, email=email, password=password)
                else:
                    User.objects.create_user(username=username, email=email, password=password, is_staff=True)
                return redirect('todos:admin_users')
            except Exception as e:
                error_message = str(e)

    users = User.objects.all().order_by('username')
    superuser_count = User.objects.filter(is_superuser=True).count()
    staff_count = User.objects.filter(is_staff=True, is_superuser=False).count()
    regular_count = User.objects.filter(is_staff=False, is_superuser=False).count()

    context = {
        'users': users,
        'superuser_count': superuser_count,
        'staff_count': staff_count,
        'regular_count': regular_count,
        'error_message': error_message,
    }
    return render(request, 'todos/admin_users.html', context)

@require_POST
@user_passes_test(lambda u: u.is_superuser, login_url='admin:login')
def admin_user_toggle_staff(request, user_id):
    u = get_object_or_404(User, id=user_id)
    if u != request.user:
        u.is_staff = not u.is_staff
        if not u.is_staff:
            u.is_superuser = False
        u.save()
    return redirect('todos:admin_users')

@require_POST
@user_passes_test(lambda u: u.is_superuser, login_url='admin:login')
def admin_user_toggle_superuser(request, user_id):
    u = get_object_or_404(User, id=user_id)
    if u != request.user:
        u.is_superuser = not u.is_superuser
        if u.is_superuser:
            u.is_staff = True
        u.save()
    return redirect('todos:admin_users')

@require_POST
@user_passes_test(lambda u: u.is_superuser, login_url='admin:login')
def admin_user_delete(request, user_id):
    u = get_object_or_404(User, id=user_id)
    if u != request.user:
        u.delete()
    return redirect('todos:admin_users')

@require_POST
def user_logout(request):
    logout(request)
    return redirect('todos:todo_list')

