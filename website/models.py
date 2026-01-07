from django.db import models
from django.utils import timezone
from django.urls import reverse
from django.contrib.auth import get_user_model
from autoslug.fields import AutoSlugField
from django.contrib.auth.models import User
from django.utils.timezone import now

User = get_user_model()


class PostCategory(models.Model):
    """
    Blog post category model.
    """

    created = models.DateTimeField(auto_now_add=True, verbose_name="Created at")
    updated = models.DateTimeField(auto_now=True, verbose_name="Created at")
    title = models.CharField(
        max_length=100, verbose_name="Title", default="Other", unique=True
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["-title"]

    def __str__(self):
        return self.title


class Post(models.Model):
    """Post model"""

    STATUS_CHOICES = (
    ("draft", "Draft"),          
    ("pending", "Pending Approval"), 
    ("published", "Published"),  
    ("rejected", "Rejected"),   
)

    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=50)
    slug = AutoSlugField(populate_from="title", unique=True, editable=True)
    body = models.TextField()
    summary_short = models.TextField(blank=True, help_text="Tóm tắt ngắn ~30 từ")
    summary_medium = models.TextField(blank=True, help_text="Tóm tắt trung bình ~100 từ")
    summary_detailed = models.TextField(blank=True, help_text="Tóm tắt chi tiết ~250 từ")
    published = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    category = models.ForeignKey(
        "PostCategory", verbose_name="Category", on_delete=models.CASCADE
    )
    snippet = models.CharField(max_length=255, default="")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    featured_image = models.ImageField(
        upload_to="posts/featured/",
        blank=True,
        null=True,
        help_text="feature image"
    )
    likes = models.PositiveIntegerField(default=0)  # New field for likes
    
    def get_absolute_url(self):
        """
        Return the canonical URL of the post.
        """
        return reverse("website:article-detail", args=[self.slug])

    class Meta:
        ordering = ("-published",)

    def __str__(self):
        return self.title + " | " + str(self.author)


class PostComment(models.Model):
    """
    Comment for blog posts.
    """

    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="comments")
    name = models.CharField(max_length=80)
    email = models.EmailField()
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ("created",)

    def __str__(self):
        return f"Comment by {self.name} on {self.post}"


class EmailMessage(models.Model):
    email = models.EmailField(max_length=254)
    subject = models.CharField(max_length=50)
    message = models.TextField(max_length=300)


class PortfolioProjects(models.Model):
    image = models.ImageField(upload_to="images/projects")
    title = models.CharField(null=True, blank=True, max_length=100)
    description = models.CharField(max_length=200, null=True, blank=True)
    codebase = models.URLField(null=True, blank=True)
    live_project = models.URLField(null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "PortfolioProject"
        verbose_name_plural = "PortfolioProject"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    event = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=now)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.event}"
