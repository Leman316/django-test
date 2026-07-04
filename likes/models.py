# from django.contrib.auth.models import User
# from django.contrib.contenttypes.fields import GenericForeignKey
# from django.contrib.contenttypes.models import ContentType
# from django.db import models


# class LikedItem(models.Model):
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
#     content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
#     object_id = models.PositiveIntegerField()
#     content_object = GenericForeignKey("content_type", "object_id")

#     class Meta:
#         constraints = [
#             models.UniqueConstraint(
#                 fields=["user", "content_type", "object_id"],
#                 name="unique_user_like",
#             )
#         ]
