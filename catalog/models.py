# catalog/models.py
from django.db import models
from django.contrib.auth.models import User


class Artist(models.Model):
    name = models.CharField(max_length=255)
    genre = models.CharField(max_length=100, blank=True)
    user = models.OneToOneField(
        User, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='artist_profile'
    )

    def __str__(self):
        return self.name


class Album(models.Model):
    title = models.CharField(max_length=255)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='albums')
    release_year = models.IntegerField()

    def __str__(self):
        return f"{self.title} by {self.artist.name}"


class Song(models.Model):
    title = models.CharField(max_length=255)
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name='songs')
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE)
    duration_string = models.CharField(max_length=10)
    lyrics = models.TextField(blank=True)

    def __str__(self):
        return self.title


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    followed_artists = models.ManyToManyField(Artist, blank=True, related_name='followers')
    liked_songs = models.ManyToManyField(Song, blank=True, related_name='liked_by')

    def __str__(self):
        return f"Profilo di {self.user.username}"