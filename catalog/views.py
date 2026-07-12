from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count
from .models import Artist, Album, Song, UserProfile
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView
from .forms import SongForm


def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile

def is_artist(user):
    return hasattr(user, 'artist_profile') and user.artist_profile is not None

def _redirect_by_role(user):
    if user.is_superuser:
        return redirect('superuser_dashboard')
    if is_artist(user):
        return redirect('artist_dashboard')
    return redirect('home')


# ── AUTH ─────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return _redirect_by_role(user)
        else:
            messages.error(request, 'Nome utente o password non corretti.')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


# ── HOME (ascoltatore) ───────────────────────────────────────────

@login_required(login_url='login')
def home(request):
    if request.user.is_superuser:
        return redirect('superuser_dashboard')
    if is_artist(request.user):
        return redirect('artist_dashboard')

    profile = get_or_create_profile(request.user)
    query = request.GET.get('q', '').strip()
    followed_artists = profile.followed_artists.all()
    liked_songs = profile.liked_songs.all()
    liked_ids = set(liked_songs.values_list('id', flat=True))
    followed_songs = Song.objects.filter(
        artist__in=followed_artists
    ).select_related('artist', 'album').order_by('artist__name', 'title')
    search_results = []
    if query:
        search_results = Song.objects.filter(
            title__icontains=query
        ).select_related('artist', 'album')
    all_artists = Artist.objects.all()
    followed_artist_ids = set(followed_artists.values_list('id', flat=True))
    return render(request, 'home.html', {
        'followed_songs': followed_songs,
        'liked_songs': liked_songs,
        'liked_ids': liked_ids,
        'search_results': search_results,
        'query': query,
        'all_artists': all_artists,
        'followed_artist_ids': followed_artist_ids,
    })


# ── LIKE / FOLLOW ────────────────────────────────────────────────

@login_required(login_url='login')
def toggle_like(request, song_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'method not allowed'}, status=405)
    profile = get_or_create_profile(request.user)
    song = get_object_or_404(Song, id=song_id)
    if song in profile.liked_songs.all():
        profile.liked_songs.remove(song)
        liked = False
    else:
        profile.liked_songs.add(song)
        liked = True
    return JsonResponse({'liked': liked, 'song_id': song_id})

@login_required(login_url='login')
def toggle_follow(request, artist_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'method not allowed'}, status=405)
    profile = get_or_create_profile(request.user)
    artist = get_object_or_404(Artist, id=artist_id)
    if artist in profile.followed_artists.all():
        profile.followed_artists.remove(artist)
        following = False
    else:
        profile.followed_artists.add(artist)
        following = True
    return JsonResponse({'following': following, 'artist_id': artist_id})


# ── DASHBOARD ARTISTA ────────────────────────────────────────────

@login_required(login_url='login')
def artist_dashboard(request):
    if not is_artist(request.user):
        return redirect('home')
    artist = request.user.artist_profile
    follower_count = artist.followers.count()
    songs = Song.objects.filter(artist=artist).annotate(
        like_count=Count('liked_by')
    ).select_related('album').order_by('-like_count')
    albums = Album.objects.filter(artist=artist).annotate(
        total_likes=Count('songs__liked_by')
    ).order_by('-total_likes')
    return render(request, 'artist_dashboard.html', {
        'artist': artist,
        'follower_count': follower_count,
        'songs': songs,
        'albums': albums,
        'top_songs': songs[:5],
    })

@login_required(login_url='login')
def song_edit(request, song_id):
    song = get_object_or_404(Song, id=song_id)
    if not request.user.is_superuser:
        if not is_artist(request.user) or song.artist != request.user.artist_profile:
            messages.error(request, 'Non puoi modificare questo brano.')
            return redirect('artist_dashboard')
    if request.method == 'POST':
        song.title = request.POST.get('title', song.title).strip()
        song.duration_string = request.POST.get('duration_string', song.duration_string).strip()
        song.lyrics = request.POST.get('lyrics', song.lyrics)
        song.save()
        messages.success(request, 'Brano aggiornato.')
        return redirect('superuser_dashboard' if request.user.is_superuser else 'artist_dashboard')
    return render(request, 'song_edit.html', {
        'song': song,
        'back_url': 'superuser_dashboard' if request.user.is_superuser else 'artist_dashboard',
    })

class SongCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Song
    form_class = SongForm
    template_name = 'song_add.html'


    def test_func(self):
        user = self.request.user
        return user.is_superuser or (hasattr(user, 'artist_profile') and user.artist_profile is not None)

    def handle_no_permission(self):
        return redirect('home')


    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        album = form.cleaned_data['album']
        
        if self.request.user.is_superuser:
            form.instance.artist = album.artist
        else:
            form.instance.artist = self.request.user.artist_profile
            
        messages.success(self.request, 'Brano aggiunto con successo.')
        return super().form_valid(form)

    def get_success_url(self):
        if self.request.user.is_superuser:
            return reverse_lazy('superuser_dashboard')
        return reverse_lazy('artist_dashboard')

# ── DASHBOARD SUPERUSER ──────────────────────────────────────────

@login_required(login_url='login')
def superuser_dashboard(request):
    if not request.user.is_superuser:
        return redirect('home')
    q_artist = request.GET.get('q', '').strip()
    q_song   = request.GET.get('qs', '').strip()
    artists = Artist.objects.annotate(
        follower_count=Count('followers', distinct=True),
        song_count=Count('song', distinct=True),
    ).order_by('name')
    if q_artist:
        artists = artists.filter(name__icontains=q_artist)
    songs = Song.objects.select_related('artist', 'album').annotate(
        like_count=Count('liked_by')
    ).order_by('artist__name', 'title')
    if q_song:
        songs = songs.filter(title__icontains=q_song)
    return render(request, 'superuser_dashboard.html', {
        'artists': artists,
        'songs': songs,
        'q_artist': q_artist,
        'q_song': q_song,
    })

@login_required(login_url='login')
def song_delete(request, song_id):
    if not request.user.is_superuser:
        return redirect('home')
    get_object_or_404(Song, id=song_id).delete()
    messages.success(request, 'Brano eliminato.')
    return redirect('superuser_dashboard')

@login_required(login_url='login')
def artist_delete(request, artist_id):
    if not request.user.is_superuser:
        return redirect('home')
    get_object_or_404(Artist, id=artist_id).delete()
    messages.success(request, 'Artista eliminato.')
    return redirect('superuser_dashboard')