from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import TemplateView
from datetime import datetime
from django.db.models import Sum



from .forms import RegisterForm, LoginForm, AdminLoginForm
from .models import Register, MenuItem,Order

# --------------------------------------------------
# HOME / USER AUTH
# --------------------------------------------------

class IndexView(View):
    """Homepage"""
    def get(self, request):
        return render(request, "index.html")


class RegisterPage(View):
    """User registration page"""

    def get(self, request):
        form = RegisterForm()
        return render(request, "register.html", {"form": form})

    def post(self, request):
        form = RegisterForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data.get("email")

            # CHECK IF EMAIL EXISTS
            if Register.objects.filter(email=email).exists():
                # KEEP OTHER VALUES BUT CLEAR ONLY EMAIL FIELD
                form.data = form.data.copy()
                form.data["email"] = ""

                return render(request, "register.html", {
                    "form": form,
                    "error": "Email already exists"
                })

            # SAVE NEW USER
            Register.objects.create(**form.cleaned_data)
            return redirect("login")

        return render(request, "register.html", {"form": form})




class LoginPage(View):
    """User login page"""
    def get(self, request):
        return render(request, "login.html")

    def post(self, request):
        username = request.POST.get("Username")
        password = request.POST.get("password")
        try:
            user = Register.objects.get(name=username, password=password)
            request.session["user_id"] = user.id
            request.session["user_name"] = user.name
            return redirect("user_home")
        except Register.DoesNotExist:
            return render(request, "login.html", {"error": "Invalid username or password"})


class UserHome(View):
    """User dashboard/home page"""
    def get(self, request):
        if "user_id" not in request.session:
            return redirect("login")
        return render(request, "user_home.html", {"username": request.session["user_name"]})


# --------------------------------------------------
# ADMIN LOGIN & DASHBOARD
# --------------------------------------------------

class AdminLoginPage(View):
    """Admin login page"""
    def get(self, request):
        form = AdminLoginForm()
        return render(request, "admin_login.html", {"form": form})

    def post(self, request):
        form = AdminLoginForm(request.POST)
        error = None
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            if username == "admin" and password == "admin123":
                return redirect("admin_dashboard")
            else:
                error = "Invalid username or password."
        return render(request, "admin_login.html", {"form": form, "error": error})


class AdminDashboardView(View):
    """Admin dashboard"""
    def get(self, request):
        context = {
            "total_users": Register.objects.count(),
            "total_orders": Order.objects.count(),
            "total_menu": MenuItem.objects.count(),
            # Sum total_amount to get total revenue
            "total_amount": Order.objects.aggregate(total=Sum('total_amount'))['total'] or 0,
            "year": datetime.now().year
        }
        return render(request, "admin_dashboard.html", context)


# --------------------------------------------------
# ADMIN — USER MANAGEMENT
# --------------------------------------------------
class AdminUserAddView(View):
    """Add new users (Admin)"""
    def get(self, request):
        users = Register.objects.all()
        form = RegisterForm()
        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": False
        })

    def post(self, request):
        form = RegisterForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data.get("email")
            phone = form.cleaned_data.get("phonenumber")

            # EMAIL DUPLICATE CHECK
            if Register.objects.filter(email=email).exists():
                form.data = form.data.copy()
                form.data["email"] = ""   # clear only email
                error = "Email already exists"
                users = Register.objects.all()
                return render(request, "admin_add_user.html", {
                    "users": users,
                    "form": form,
                    "edit_mode": False,
                    "error": error
                })

            # PHONE VALIDATION
            if len(str(phone)) != 10:
                error = "Phone number must be exactly 10 digits."
                users = Register.objects.all()
                return render(request, "admin_add_user.html", {
                    "users": users,
                    "form": form,
                    "edit_mode": False,
                    "error": error
                })

            Register.objects.create(**form.cleaned_data)
            return redirect("admin_add_user")

        users = Register.objects.all()
        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": False
        })



class AdminUserEditView(View):
    """Edit existing users (Admin)"""
    def get(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        form = RegisterForm(initial={
            "name": user.name,
            "email": user.email,
            "password": user.password,
            "phonenumber": user.phonenumber,
        })
        users = Register.objects.all()

        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": True,
            "edit_user": user
        })

    def post(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        form = RegisterForm(request.POST)

        if form.is_valid():

            new_email = form.cleaned_data.get("email")
            phone = form.cleaned_data.get("phonenumber")

            # EMAIL DUPLICATE CHECK (exclude self)
            if Register.objects.filter(email=new_email).exclude(id=user.id).exists():
                form.data = form.data.copy()
                form.data["email"] = ""
                users = Register.objects.all()
                return render(request, "admin_add_user.html", {
                    "users": users,
                    "form": form,
                    "edit_mode": True,
                    "edit_user": user,
                    "error": "Email already exists"
                })

            # PHONE VALIDATION
            if len(str(phone)) != 10:
                users = Register.objects.all()
                error = "Phone number must be exactly 10 digits."
                return render(request, "admin_add_user.html", {
                    "users": users,
                    "form": form,
                    "edit_mode": True,
                    "edit_user": user,
                    "error": error
                })

            # UPDATE USER
            for field, value in form.cleaned_data.items():
                setattr(user, field, value)
            user.save()

            return redirect("admin_add_user")

        users = Register.objects.all()
        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": True,
            "edit_user": user
        })



class AdminUserDeleteView(View):
    """Delete users (Admin)"""
    def get(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        user.delete()
        return redirect("admin_add_user")


# --------------------------------------------------
# ADMIN — MENU MANAGEMENT
# --------------------------------------------------

class AdminMenuView(View):
    """Admin menu management page"""
    def get(self, request):
        menu_items = MenuItem.objects.all().order_by("-id")
        return render(request, "admin_menu.html", {"menu_items": menu_items})

    def post(self, request):
        MenuItem.objects.create(
            category=request.POST.get("category"),
            name=request.POST.get("name"),
            price=request.POST.get("price"),
            ingredients=request.POST.get("ingredients"),
            image=request.FILES.get("image")
        )
        return redirect("admin_menu")


class EditMenuView(View):
    """Edit menu item (Admin)"""
    def post(self, request, id):
        item = get_object_or_404(MenuItem, id=id)
        item.category = request.POST.get("category")
        item.name = request.POST.get("name")
        item.price = request.POST.get("price")
        item.ingredients = request.POST.get("ingredients")
        if request.FILES.get("image"):
            item.image = request.FILES.get("image")
        item.save()
        return redirect("admin_menu")


class DeleteMenuView(View):
    """Delete menu item (Admin)"""
    def get(self, request, id):
        item = get_object_or_404(MenuItem, id=id)
        item.delete()
        return redirect("admin_menu")


# --------------------------------------------------
# USER — MENU PAGE (Frontend)
# --------------------------------------------------

class MenuPageView(TemplateView):
    """Frontend menu page for users"""
    template_name = "menu.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_category = self.request.GET.get("category", "Breakfast")
        context["categories"] = ["Breakfast", "Lunch", "Dinner"]
        context["selected_category"] = selected_category
        context["menu_items"] = MenuItem.objects.filter(category=selected_category)
        return context






class CartView(View):
    template_name = 'cart.html'

    def post(self, request):
        item_id = request.POST.get('item_id')
        quantity = int(request.POST.get('quantity', 1))
        item = get_object_or_404(MenuItem, id=item_id)
        total_price = item.price * quantity

        context = {
            'item': item,
            'quantity': quantity,
            'total_price': total_price
        }
        return render(request, self.template_name, context)

    # Optional: redirect GET requests back to menu
    def get(self, request):
        return redirect('menu')
    



class PaymentView(View):
    """Handles the payment page and order creation"""

    def get(self, request):
        # Get the data passed from the cart page
        name = request.GET.get('name')
        price = request.GET.get('price')
        quantity = request.GET.get('quantity')
        total = request.GET.get('total')
        image = request.GET.get('image')

        context = {
            'name': name,
            'price': price,
            'quantity': quantity,
            'total': total,
            'image': image,
        }
        return render(request, 'payment.html', context)

    def post(self, request):
        # Ensure user is logged in
        if "user_id" not in request.session:
            return redirect("login")

        user = get_object_or_404(Register, id=request.session["user_id"])

        # Correctly get the payment method from the form
        payment_method = request.POST.get('payment_method')
        if not payment_method:
            # Fallback to default payment method
            payment_method = "Cash"

        # Get order details from hidden fields
        name = request.POST.get('name')
        price = float(request.POST.get('price', 0))
        quantity = int(request.POST.get('quantity', 1))
        total = float(request.POST.get('total', price * quantity))
        image = request.POST.get('image')

        # Create the order
        Order.objects.create(
            user=user,
            item_name=name,
            item_price=price,
            quantity=quantity,
            total_amount=total,
            image_url=image,
            payment_method=payment_method,
        )

        # Redirect to order success page
        return redirect('order_success')
    


def order_success(request):
    return render(request, 'order_success.html')



class AdminOrderList(View):
    def get(self, request):
        orders = Order.objects.all().order_by('-ordered_at')
        return render(request, 'admin_orders.html', {'orders': orders})



class UserOrdersView(View):
    def get(self, request):
        user = request.session.get("user_id")  # or request.user if using Django auth

        if not user:
            return redirect('login')

        orders = Order.objects.filter(user_id=user).order_by('-ordered_at')

        return render(request, "user_orders.html", {"orders": orders})
