from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, render
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAdminUser
from django.views.generic import (
    TemplateView,
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.views.generic import FormView
from .models import Post, PostComment, EmailMessage, PostCategory
from .forms import PostForm, EmailPostForm, CommentForm, ContactForm
from .serializers import PostSerializer, PostCommentSerializer, PostCategorySerializer
from rest_framework import generics



class HomePageView(TemplateView):
    """
    Website landing page.
    """

    template_name = "website/home.html"


class PostsListView(ListView):
    """
    Blog posts page.
    """

    model = Post
    template_name = "website/blog.html"
    ordering = ["-published"]
    paginate_by = 4


class PostArticleView(DetailView):
    """
    Post article page.
    """

    model = Post
    template_name = "../templates/website/article.html"


class AddCommentView(CreateView):
    """
    Add comment to post article.
    """

    model = PostComment
    form_class = CommentForm
    template_name = "../templates/website/article-comment.html"

    def form_valid(self, form):
        form.instance.post_id = self.kwargs["pk"]
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "website:article-detail", kwargs={"slug": self.kwargs["slug"]}
        )


def post_share(request, post_slug):
    """
    Share blog post.
    """
    post = get_object_or_404(Post, slug=post_slug, status="published")
    sent = False

    if request.method == "POST":
        form = EmailPostForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            post_url = request.build_absolute_uri(post.get_absolute_url())
            subject = f"{cd['name']} would recommend reading f{post.title}"
            message = f"Read {post.title} at {post_url}\n\n {cd['name']}'s comments: {cd['comments']}"
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [cd["to"]])
            sent = True
    else:
        form = EmailPostForm()
    return render(
        request, "website/share.html", {"post": post, "form": form, "sent": sent}
    )


class AddPostView(LoginRequiredMixin, CreateView):
    """
    Create new post article.
    """

    model = Post
    form_class = PostForm
    template_name = "website/post-new.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super(AddPostView, self).form_valid(form)


class UpdatePostView(LoginRequiredMixin, UpdateView):
    """
    Update a given post article.
    """

    model = Post
    form_class = PostForm
    template_name = "website/edit-post.html"
    # fields = ['title', 'body', 'status']


class DeletePostView(DeleteView):
    """
    Delete a given post article.
    """

    model = Post
    template_name = "website/delete-post.html"
    success_url = reverse_lazy("website:blog")


class AboutPageView(TemplateView):
    template_name = "website/about.html"


class PortfolioPageView(TemplateView):
    template_name = "website/portfolio.html"


class ContactFormView(FormView):
    template_name = "website/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("website:success")

    def form_valid(self, form):
        email = form.cleaned_data["from_email"]
        subject = form.cleaned_data["subject"]
        message = form.cleaned_data["message"]
        msg = EmailMessage(email=email, subject=subject, message=message)
        msg.save()
        send_mail(subject, message, email, [settings.EMAIL_RECIPIENT])
        return super().form_valid(form)


class EmailSuccess(TemplateView):
    template_name = "website/success.html"


def category_view(request, cats):
    """
    Category view
    """
    category_posts = Post.objects.filter(category=cats.replace("-", " "))
    return render(
        request,
        "website/categories.html",
        {"cats": cats.title().replace("-", " "), "category_posts": category_posts},
    )
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

class MyPostListAPIView(ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user).order_by("-created")


class PostListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        posts = Post.objects.all().order_by("-published")
        serializer = PostSerializer(posts, many=True)
        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        # BƯỚC 1: DÙNG request.data trực tiếp (KHÔNG tạo dict mới)
        serializer = PostSerializer(data=request.data)

        if serializer.is_valid():
            # BƯỚC 2: GÁN AUTHOR TRƯỚC KHI SAVE → chắc chắn không bị null
            serializer.save(author=request.user, status="pending")   # ⬅ DEFAULT
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PostDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        try:
            return Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return None

    def get(self, request, pk, *args, **kwargs):
        post = self.get_object(pk)
        if post is None:
            return Response(
                {"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = PostSerializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk, *args, **kwargs):
        post = self.get_object(pk)
        if post is None:
            return Response(
                {"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND
            )
        data = {
            "user": request.user.id,
            "title": request.data.get("title"),
            "body": request.data.get("body"),
            "snippet": request.data.get("snippet"),
            "status": request.data.get("status"),
        }
        serializer = PostSerializer(post, data=data, partial=True)
        if serializer.is_valid():
            if post.user.id == request.user.id:
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(
                {"error": "You are not authorized to edit this post"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk, *args, **kwargs):
        post = self.get_object(pk)
        if post is None:
            return Response(
                {"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND
            )
        if post.user.id == request.user.id:
            post.delete()
            return Response({"res": "Object deleted!"}, status=status.HTTP_200_OK)
        return Response(
            {"error": "You are not authorized to delete this post"},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class CommentAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        try:
            return Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            return None

    def get(self, request, pk, *args, **kwargs):
        post = self.get_object(pk)
        if post is None:
            return Response(
                {"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND
            )
        comments = PostComment.objects.filter(post=post)
        serializer = PostCommentSerializer(comments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

   
    def post(self, request, pk, *args, **kwargs):
        post = self.get_object(pk)
        if post is None:
            return Response({"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

        data = {
            "name": request.data.get("name"),
            "email": request.data.get("email"),
            "body": request.data.get("body"),
        }

        serializer = PostCommentSerializer(data=data)
        if serializer.is_valid():
            serializer.save(post=post)  # gán post trực tiếp
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class CategoryListAPIView(generics.ListCreateAPIView):
    queryset = PostCategory.objects.all()
    serializer_class = PostCategorySerializer
    permission_classes = [AllowAny]

class AdminCategoryAPIView(generics.ListCreateAPIView):
    queryset = PostCategory.objects.all()
    serializer_class = PostCategorySerializer
    permission_classes = [IsAdminUser]
class AdminCategoryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PostCategory.objects.all()
    serializer_class = PostCategorySerializer
    permission_classes = [IsAdminUser]


class CategoryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PostCategory.objects.all()
    serializer_class = PostCategorySerializer
    permission_classes = [AllowAny]

    
class PostByCategoryAPIView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [AllowAny]


    def get_queryset(self):
        category_id = self.kwargs["pk"]
        return Post.objects.filter(category_id=category_id, status="published")


from rest_framework import generics, permissions
from .models import Post
from .serializers import PostSerializer

class PublicPostListAPIView(generics.ListAPIView):
    queryset = Post.objects.filter(status="published")
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]

class PublicPostDetailAPIView(generics.RetrieveAPIView):
    queryset = Post.objects.filter(status="published")
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]


from rest_framework.permissions import AllowAny

class LikePostAPIView(APIView):
    permission_classes = [AllowAny]  # Anyone can like public posts

    def post(self, request, pk, *args, **kwargs):
        try:
            post = Post.objects.get(pk=pk, status="published")
        except Post.DoesNotExist:
            return Response({"error": "Post not found or not published"}, status=status.HTTP_404_NOT_FOUND)

        post.likes += 1
        post.save()
        return Response({"message": "Post liked successfully", "likes": post.likes}, status=status.HTTP_200_OK)
from rest_framework.permissions import IsAdminUser

class ApprovePostAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        post.status = "published"
        post.save()
        return Response({"message": "Post approved"}, status=status.HTTP_200_OK)


class RejectPostAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        post.status = "rejected"
        post.save()
        return Response({"message": "Post rejected"}, status=status.HTTP_200_OK)

class AdminPendingPostsAPIView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return Post.objects.filter(status="pending").order_by("-created")
class AdminFilterPostAPIView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        status_param = self.request.query_params.get("status")
        if status_param:
            return Post.objects.filter(status=status_param).order_by("-created")
        return Post.objects.all().order_by("-created")
from django.db.models import Q

class AdminSearchPostAPIView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        query = self.request.query_params.get("q", "")
        return Post.objects.filter(
            Q(title__icontains=query) |
            Q(body__icontains=query) |
            Q(author__username__icontains=query) |
            Q(category__name__icontains=query)
        ).order_by("-created")
class AdminPostStatsAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({
            "total_posts": Post.objects.count(),
            "pending": Post.objects.filter(status="pending").count(),
            "published": Post.objects.filter(status="published").count(),
            "rejected": Post.objects.filter(status="rejected").count(),
            "drafts": Post.objects.filter(status="draft").count(),
        })
class AdminForceDeletePostAPIView(APIView):
    permission_classes = [IsAdminUser]

    def delete(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        post.delete()
        return Response({"message": "Post permanently deleted"}, status=200)
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Notification
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
@api_view(['GET'])
@permission_classes([IsAuthenticated])  # Bắt buộc phải login mới lấy được
def get_notifications(request):
    """
    API trả về danh sách thông báo của user hiện tại
    """
    # Lấy tất cả thông báo của user, sắp xếp mới nhất trước
    notifications = Notification.objects.filter(user=request.user).order_by('-id')  # dùng -id vì chắc chắn có

    data = []
    for noti in notifications:
        data.append({
            "id": noti.id,
            "event": noti.event,
            "message": noti.message,
            "is_read": noti.is_read,
            # Nếu model có field thời gian (ví dụ created_at hoặc timestamp), thêm vào:
            # "created_at": noti.created_at.isoformat() if hasattr(noti, 'created_at') else None,
        })

    return Response(data)
@api_view(['POST'])
def mark_as_read(request, pk):
    n = Notification.objects.get(pk=pk, user=request.user)
    n.is_read = True
    n.save()
    return Response({"status": "ok"})
