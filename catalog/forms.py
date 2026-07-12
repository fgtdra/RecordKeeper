# catalog/forms.py
from django import forms
from .models import Song, Album

class SongForm(forms.ModelForm):
    class Meta:
        model = Song
        fields = ['title', 'album', 'duration_string', 'lyrics']
        
    def __init__(self, *args, **kwargs):

        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        

        if self.user and not self.user.is_superuser:
            if hasattr(self.user, 'artist_profile') and self.user.artist_profile:
                self.fields['album'].queryset = Album.objects.filter(artist=self.user.artist_profile)
            else:
                self.fields['album'].queryset = Album.objects.none()