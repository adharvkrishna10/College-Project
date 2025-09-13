from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout

def user_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('user_register')

        # Check if username or email already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('user_register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('user_register')

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        messages.success(request, "User registered successfully.")
        return redirect('user_login')

    return render(request, 'register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully.")
            # Redirect based on user role
            if user.is_staff:
                return redirect('admin_home')  # Redirect staff (admin) users
            else:
                return redirect('home')        # Redirect regular users
        else:
            messages.error(request, "Invalid credentials.")
            return redirect('home')

    return render(request, 'login.html')



def home(request):
    user = request.user
    return render(request, 'home.html',{'user':user})

def logout_view(request):
    logout(request)
    return redirect('user_login') 


def admin_home(request):
    user = request.user
    return render(request, 'admin_home.html',{'user':user})



from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.shortcuts import render
from django.http import JsonResponse

def all_users(request):
    query = request.GET.get('q', '')
    users_list = User.objects.filter(username__icontains=query) | User.objects.filter(email__icontains=query)
    paginator = Paginator(users_list.order_by('-date_joined'), 3)  # 3 users per page
    page_number = request.GET.get('page')
    users = paginator.get_page(page_number)

    # AJAX request
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = ""
        for user in users:
            html += f"""
                <tr>
                    <td>{user.pk}</td>
                    <td>{user.id}</td>
                    <td>
                        <img src='/static/admin/images/faces/face1.jpg' alt='image' />
                        <span class='pl-2'>{user.username}</span>
                    </td>
                    <td>{user.email}</td>
                    <td>{user.date_joined.strftime('%d %b %Y')}</td>
                    <td>
                        <div class='badge badge-outline-{"primary" if user.is_staff else "success"}'>
                            {"Admin" if user.is_staff else "User"}
                        </div>
                    </td>
                </tr>
            """
        if not users:
            html = "<tr><td colspan='6'>No users found.</td></tr>"

        # Pagination HTML
        pagination_html = ""
        if users.paginator.num_pages > 1:
            pagination_html += '<ul class="pagination justify-content-center mt-3">'
            if users.has_previous():
                pagination_html += f'<li class="page-item"><a class="page-link" href="?q={query}&page=1">&laquo;</a></li>'
                pagination_html += f'<li class="page-item"><a class="page-link" href="?q={query}&page={users.previous_page_number()}">&lsaquo;</a></li>'
            else:
                pagination_html += '<li class="page-item disabled"><span class="page-link">&laquo;</span></li>'
                pagination_html += '<li class="page-item disabled"><span class="page-link">&lsaquo;</span></li>'

            pagination_html += f'<li class="page-item active"><span class="page-link">{users.number}</span></li>'

            if users.has_next():
                pagination_html += f'<li class="page-item"><a class="page-link" href="?q={query}&page={users.next_page_number()}">&rsaquo;</a></li>'
                pagination_html += f'<li class="page-item"><a class="page-link" href="?q={query}&page={users.paginator.num_pages}">&raquo;</a></li>'
            else:
                pagination_html += '<li class="page-item disabled"><span class="page-link">&rsaquo;</span></li>'
                pagination_html += '<li class="page-item disabled"><span class="page-link">&raquo;</span></li>'
            pagination_html += '</ul>'

        return JsonResponse({'html': html, 'pagination': pagination_html})

    return render(request, 'all_users.html', {
        'users': users,
        'query': query,
    })



from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

@csrf_exempt  # Or use CSRF token properly
@login_required
def delete_user(request, user_id):
    if request.method == 'POST':
        if not request.user.is_staff:
            return JsonResponse({'error': 'Permission denied'}, status=403)

        try:
            user = User.objects.get(pk=user_id)
            if user.is_staff:
                return JsonResponse({'error': 'Cannot delete admin users'}, status=403)
            user.delete()
            return JsonResponse({'success': True})
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=404)

    return JsonResponse({'error': 'Invalid request method'}, status=400)
