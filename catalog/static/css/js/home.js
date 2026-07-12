
document.addEventListener("click", function (e) {
    const likeBtn = e.target.closest(".like-btn");
    if (!likeBtn) return;

    e.preventDefault();

    fetch(`/song/${likeBtn.dataset.songId}/like/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": likeBtn.dataset.csrf,
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Errore HTTP ${response.status}`);
        }
        return response.json();
    })
    .then(data => {

        likeBtn.classList.toggle("like-btn--active", data.liked);

        // aggiorna la sezione "Mi piace"
        location.reload();
    })
    .catch(err => console.error("Errore Like:", err));
});

// FOLLOW ARTISTA

document.addEventListener("click", function (e) {
    const followBtn = e.target.closest(".follow-btn");
    if (!followBtn) return;

    e.preventDefault();

    fetch(`/artist/${followBtn.dataset.artistId}/follow/`, {
        method: "POST",
        headers: {
            "X-CSRFToken": followBtn.dataset.csrf,
            "X-Requested-With": "XMLHttpRequest"
        }
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Errore HTTP ${response.status}`);
        }
        return response.json();
    })
    .then(data => {

        document
            .querySelectorAll(
                `.follow-btn[data-artist-id="${followBtn.dataset.artistId}"]`
            )
            .forEach(btn => {
                btn.classList.toggle("follow-btn--active", data.following);
                btn.textContent = data.following ? "Seguito" : "Segui";
            });


        location.reload();
    })
    .catch(err => console.error("Errore Follow:", err));
});