from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views
from .feeds import LatestPostsFeed
from .summarizer import summarize_text
from .views import ApprovePostAPIView, RejectPostAPIView, AdminForceDeletePostAPIView, AdminPendingPostsAPIView, AdminFilterPostAPIView, AdminSearchPostAPIView, AdminPostStatsAPIView, get_notifications
app_name = "website"

urlpatterns = [
    # TODO add blog categories
    path("", views.HomePageView.as_view(), name="home"),
    path("about/", views.AboutPageView.as_view(), name="about"),
    path("portfolio/", views.PortfolioPageView.as_view(), name="portfolio"),
    path("contact/", views.ContactFormView.as_view(), name="contact"),
    path("success/", views.EmailSuccess.as_view(), name="success"),
    path("blog/", views.PostsListView.as_view(), name="blog"),
    path("blog/article/post-new/", views.AddPostView.as_view(), name="post-new"),
    path(
        "blog/article/<slug:slug>/",
        views.PostArticleView.as_view(),
        name="article-detail",
    ),
    path(
        "blog/article/<slug:slug>/edit/",
        views.UpdatePostView.as_view(),
        name="update_post",
    ),
    path(
        "blog/article/<int:pk>/<slug:slug>/comment/",
        views.AddCommentView.as_view(),
        name="comment_post",
    ),
    path(
        "blog/article/<slug:slug>/delete/",
        views.DeletePostView.as_view(),
        name="delete_post",
    ),
    path("blog/article/<slug:post_slug>/share/", views.post_share, name="post_share"),
    path("feed/", LatestPostsFeed(), name="post_feed"),
    # REST API
    path("blog/api/v1/", views.PostListAPIView.as_view(), name="blog_api"),
    path("blog/api/v1/<int:pk>/", views.PostDetailAPIView.as_view()),
    path("blog/api/v1/<int:pk>/comment/", views.CommentAPIView.as_view()),
    path("categories/", views.CategoryListAPIView.as_view(), name="category_list"),
    path("categories/<int:pk>/", views.CategoryDetailAPIView.as_view(), name="category_detail"),
    path("admin/categories/", views.AdminCategoryAPIView.as_view(), name="admin-category-list"),
    path("admin/categories/<int:pk>/", views.AdminCategoryDetailAPIView.as_view(), name="admin-category-detail"),
    path("blog/api/v1/<int:pk>/like/", views.LikePostAPIView.as_view(), name="like_post"),
    path("categories/<int:pk>/posts/", views.PostByCategoryAPIView.as_view(), name="posts_by_category"),
    path('api/summarize/', summarize_text, name='api_summarize'),
    path("admin/posts/pending/", AdminPendingPostsAPIView.as_view(), name="admin-posts-pending"),
    path("admin/posts/filter/", AdminFilterPostAPIView.as_view(), name="admin-posts-filter"),
    path("admin/posts/search/", AdminSearchPostAPIView.as_view(), name="admin-posts-search"),
    path("admin/posts/stats/", AdminPostStatsAPIView.as_view(), name="admin-posts-stats"),
    path("posts/<int:pk>/approve/", ApprovePostAPIView.as_view(), name="approve-post"),
    path("posts/<int:pk>/reject/", RejectPostAPIView.as_view(), name="reject-post"),
    path("admin/posts/<int:pk>/delete/", AdminForceDeletePostAPIView.as_view(), name="admin-force-delete-post"),
    
    path(
    "blog/api/v1/my-posts/",
    views.MyPostListAPIView.as_view(),
    name="my-posts",
),
    path('api/notifications/', get_notifications),




]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
