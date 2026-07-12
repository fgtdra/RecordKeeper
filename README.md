# RecordKeeper
RecordKeeper is a full‑stack music manager built with Django. It allows artists to manage their songs, users to explore the catalogue, and administrators to oversee the entire platform.

## Features
- User roles – Superuser, Artist, and regular User with distinct permissions.
- Song management – Artists can add, edit, and delete their own tracks.
- Catalogue browsing – Users can search songs, follow artists, and add likes.
- Admin oversight – Superusers have full control over all content and users.

## To test (Demo Account)

| Role | Username | Password | Permissions |
|------|----------|----------|-------------|
| Superuser | superuser | record_boss | Full CRUD on all songs and users |
| Artist | record_artist | record_artist_password | Can add, edit, and delete their own songs |
| User | record_user | record_password | Can like songs, follow artists, and search the catalogue |

## URL deployment
https://recordkeeper-1.onrender.com
