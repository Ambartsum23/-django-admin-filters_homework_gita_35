from django.urls import path
from library import views as lib_views

urlpatterns = [
    path('library/', lib_views.BookListView.as_view(), name='book_list'),
    path('library/<int:book_id>/', lib_views.BookDetailView.as_view(), name='book_detail'),
    path('library/add/', lib_views.AddBookView.as_view(), name='add_book'),
    path('library/author/add/', lib_views.add_author, name='add_author'),
    path('book/<int:book_id>/borrow/', lib_views.borrow_book, name='library_borrow_book'),
    path('loans/<int:loan_id>/return/', lib_views.return_loan, name='library_return_loan'),
    path('library/<int:pk>/edit/', lib_views.EditBookView.as_view(), name='edit_book'),
    path('book/<int:book_id>/comment/add/', lib_views.CommentCreateView.as_view(), name='add_comment'),
    path('comment/<int:pk>/edit/', lib_views.CommentUpdateView.as_view(), name='edit_comment'),
    path('comment/<int:pk>/delete/', lib_views.CommentDeleteView.as_view(), name='delete_comment'),
    # path('library/', lib_views.book_list, name='book_list'),
    # path('library/<int:book_id>/', lib_views.book_detail, name='book_detail'),
    # path('library/add/', lib_views.add_book, name='add_book'),
    # path('library/<int:book_id>/edit/', lib_views.edit_book, name='edit_book'),

]
