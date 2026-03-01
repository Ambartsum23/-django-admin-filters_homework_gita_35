from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import PermissionRequiredMixin, LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView  # <-- Добавь DeleteView

from .forms import BorrowForm, BookForm, AuthorForm, CommentForm
from .models import Book, Loan, Comment


class BookListView(ListView):
    model = Book
    template_name = 'library/book_list.html'
    context_object_name = 'books'

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(title__icontains=q)

        author_id = self.request.GET.get('author')
        if author_id:
            queryset = queryset.filter(author_id=author_id)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['q'] = self.request.GET.get('q', '')
        return context


# def book_list(request):
#     q = request.GET.get('q', '').strip()
#     author_id = request.GET.get('author', '').strip()
#     print()
#     books = Book.objects.select_related('author').prefetch_related('tags')
#
#     if q:
#         books = books.filter(title__icontains=q)
#
#     if author_id:
#         books = books.filter(author_id=author_id)
#
#     open_loans = Loan.objects.filter(returned_at__isnull=True).select_related('student', 'book')
#     books = books.prefetch_related(Prefetch('loans', queryset=open_loans, to_attr='open_loans'))
#
#     authors = Author.objects.order_by('name')
#
#     return render(
#         request,
#         'library/book_list.html',
#         {
#             'books': books.order_by('title'),
#             'authors': authors,
#             'q': q,
#             'author_id': author_id,
#         },
#     )
class BookDetailView(DetailView):
    model = Book
    template_name = 'library/book_detail.html'
    context_object_name = 'book'
    pk_url_kwarg = 'book_id'


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context


#
# def book_detail(request, book_id):
#     open_loans = Loan.objects.filter(returned_at__isnull=True).select_related('student')
#
#     book = get_object_or_404(
#         Book.objects.select_related('author').prefetch_related('tags').prefetch_related(
#             Prefetch('loans', queryset=open_loans, to_attr='open_loans')
#         ),
#         id=book_id,
#     )
#
#     current_loan = book.open_loans[0] if getattr(book, 'open_loans', []) else None
#     borrow_form = BorrowForm()
#
#     return render(
#         request,
#         'library/book_detail.html',
#         {
#             'book': book,
#             'current_loan': current_loan,
#             'borrow_form': borrow_form,
#         },
#     )


def borrow_book(request, book_id):
    if request.method != 'POST':
        return redirect('book_detail', book_id=book_id)
    book = get_object_or_404(Book, id=book_id)

    if Loan.objects.filter(book=book, returned_at__isnull=True).exists():
        return redirect('book_detail', book_id=book_id)

    form = BorrowForm(request.POST)

    if form.is_valid():
        loan = form.save(commit=False)
        loan.book = book
        loan.save()

    return redirect('book_detail', book_id=book_id)


def return_loan(request, loan_id):
    if request.method != 'POST':
        return redirect('book_list')
    loan = get_object_or_404(Loan, id=loan_id)
    if loan.returned_at is None:
        loan.returned_at = timezone.now()
    loan.save(update_fields=['returned_at'])
    return redirect('book_detail', book_id=loan.book_id)


class AddBookView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Book
    template_name = 'library/add_book.html'
    form_class = BookForm

    def test_func(self):
        return self.request.user.is_staff

    def get_success_url(self):
        return reverse_lazy('book_detail', kwargs={'book_id': self.object.pk})


# def add_book(request):
#     if request.method == 'POST':
#         form = BookForm(request.POST, request.FILES)
#         if form.is_valid():
#             book = form.save(commit=False)
#             book.save()
#             return redirect('book_detail', book_id=book.id)
#     else:
#         form = BookForm()
#     return render(request, 'library/add_book.html', {'form': form})


class EditBookView(PermissionRequiredMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'library/edit_book.html'
    permission_required = 'library.change_book'
    raise_exception = True

    def get_success_url(self):
        return reverse_lazy('book_detail', kwargs={'book_id': self.object.pk})


# @permission_required("library.edit_book")
# def edit_book(request, book_id):
#     book = get_object_or_404(Book, id=book_id)
#     if request.method == 'POST':
#         form = BookForm(request.POST, request.FILES, instance=book)
#         if form.is_valid():
#             book = form.save()
#             return redirect('book_detail', book_id=book.id)
#     else:
#         form = BookForm(instance=book)
#     return render(request, 'library/edit_book.html', {'form': form, 'book': book})


@permission_required("library.add_author")
def add_author(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save()
            return redirect('book_list')
    else:
        form = AuthorForm()
    return render(request, 'library/add_author.html', {'form': form})

# CREATE
class CommentCreateView(LoginRequiredMixin, CreateView):
    model = Comment
    form_class = CommentForm

    def form_valid(self, form):
        book = get_object_or_404(Book, id=self.kwargs['book_id'])
        form.instance.book = book
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('book_detail', kwargs={'book_id': self.kwargs['book_id']})

# UPDATE
class CommentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'library/comment_form.html'

    def test_func(self):
        comment = self.get_object()
        # Разрешаем редактировать только автору коммента или админу
        return self.request.user == comment.user or self.request.user.is_superuser

    def get_success_url(self):
        return reverse('book_detail', kwargs={'book_id': self.object.book.id})

# DELETE
class CommentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    template_name = 'library/comment_confirm_delete.html'

    def test_func(self):
        comment = self.get_object()
        return self.request.user == comment.user or self.request.user.is_superuser

    def get_success_url(self):
        return reverse('book_detail', kwargs={'book_id': self.object.book.id})