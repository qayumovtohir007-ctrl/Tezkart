from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView
from django.views.generic import ListView, DetailView
from django.views.generic import TemplateView, FormView

from app.form import RegisterForm, EmailLoginForm, ContactForm
from app.models import Portfolio, Product, User
from app.utils import generate_code, send_register_email,send_reset_email


class IndexView(LoginRequiredMixin, ListView):
    template_name = 'index.html'

    model = Product
    paginate_by = 3
    context_object_name = 'products'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["star_range"] = range(1, 6)
        context["top_products"] = Product.objects.order_by('-review')[:4]
        return context


class MahsulotListView(LoginRequiredMixin, ListView):
    template_name = 'mahsulotlar.html'
    model = Product
    paginate_by = 3
    context_object_name = 'products'

    def get_queryset(self):
        queryset = Product.objects.all()
        q = self.request.GET.get('q')

        sort = self.request.GET.get('sort')
        if sort == 'title_asc':
            queryset = queryset.order_by('title')
        elif sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'rating_desc':
            queryset = queryset.order_by('-review')

        if q:
            queryset = queryset.filter(
                Q(title__icontains=q))


        return queryset

class MahsulotDetailView(DetailView):
    template_name = 'mahsulot-detail.html'
    model = Product
    context_object_name = 'product'

class BizHaqimizdaView(TemplateView):
    template_name = 'biz-haqimizda.html'

class BlogListView(ListView):
    model = Portfolio
    paginate_by = 3
    template_name = 'blog.html'
    context_object_name = 'portfolio'

class BlogDetailView(DetailView):
    template_name = 'blog-detail.html'

    model = Portfolio
    context_object_name = 'portfolio'

class CheckoutView(TemplateView):
    template_name = 'checkout.html'


class ForgotPasswordView(TemplateView):
    template_name = 'forgot-password.html'

    def post(self, request, *args, **kwargs):
        email = request.POST.get('email')

        user = User.objects.filter(email=email).first()

        if not user:
            return render(request, self.template_name, {
                'error': 'Bunday foydalanuvchi topilmadi'
            })

        code = generate_code()

        request.session['reset_code'] = str(code)
        request.session['reset_user_id'] = user.id

        send_reset_email(user.email, code)  # 👈 ALBATTA ALMASHTIR

        return redirect('reset-password')

class ResetPasswordView(TemplateView):
    template_name = 'reset-password.html'

    def post(self, request, *args, **kwargs):
        # 1. Ma'lumotlarni olish
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Sessiyadagi ID ni olish (Verify yoki Reset kalitlarini tekshiring)
        user_id = request.session.get('reset_user_id') or request.session.get('verify_user_id')

        # 2. Tekshiruv (Inputlar bo'sh emasmi?)
        if not password or not confirm_password:
            return render(request, self.template_name, {'error': 'Parollarni to‘liq kiriting'})

        # 3. Parollar mosligini tekshirish
        if password != confirm_password:
            return render(request, self.template_name, {'error': 'Parollar bir xil emas'})

        # 4. Foydalanuvchini topish
        user = User.objects.filter(id=user_id).first()

        if not user:
            # Agar foydalanuvchi topilmasa, sessiya o'lgan bo'ladi
            return redirect('forgot_password')

        # 5. Parolni saqlash
        user.set_password(password)
        user.save()

        # 6. MUHIM: Sessiyani faqat muvaffaqiyatli tugagandan keyin tozalash
        request.session.flush()

        return redirect('login')
class SavatchaView(TemplateView):
    template_name = 'savatcha.html'

class AloqaView(FormView):
    template_name = 'aloqa.html'
    form_class = ContactForm
    success_url = reverse_lazy("index")

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


# -------------------- Auth


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "register.html"
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        response = super().form_valid(form)

        user = self.object
        code = generate_code()

        self.request.session["verify_user_id"] = user.id
        self.request.session["verify_code"] = str(code)
        send_register_email(to_email=user.email, code=code)

        return redirect("verify-email")

class VerifyEmailView(TemplateView):
    template_name = "confrim-password.html"

    def post(self, request, *args, **kwargs):
        if request.POST.get("code") != request.session.get("verify_code"):
            return redirect("verify-email")

        user = User.objects.get(id=request.session["verify_user_id"])
        user.is_active = True
        user.save()

        request.session.pop("verify_code", None)
        request.session.pop("verify_user_id", None)
        return redirect("login")


class UserLoginView(LoginView):
    authentication_form = EmailLoginForm
    template_name = "login.html"
    redirect_authenticated_user = True




class UserLogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("login")

    def post(self, request):
        logout(request)
        return redirect("login")
