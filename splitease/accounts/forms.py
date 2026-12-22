from io import BytesIO
from uuid import uuid4
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.files.base import ContentFile
from PIL import Image, ImageOps
from .models import Profile


class Register(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")


class ProfileForm(forms.Form):
    nickname = forms.CharField(max_length=30, label="What do friends call you?")
    upi = forms.CharField(max_length=60, required=False, label="UPI ID (optional)")
    photo = forms.ImageField()

    def compressed(self):
        f = self.cleaned_data["photo"]
        if f.size > 8 * 1024 * 1024:
            raise ValueError("Photo must be under 8 MB.")
        f.seek(0)
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        im = ImageOps.fit(im, (256, 256))
        buf = BytesIO()
        im.save(buf, "JPEG", quality=80, optimize=True)
        return ContentFile(buf.getvalue(), name=f"{uuid4().hex}.jpg")

    def save(self, user):
        photo = self.compressed()
        profile = Profile.objects.filter(user=user).first() or Profile(user=user)
        if profile.photo:
            profile.photo.delete(save=False)
        profile.nickname, profile.upi = (
            self.cleaned_data["nickname"],
            self.cleaned_data["upi"],
        )
        profile.photo = photo
        profile.save()
