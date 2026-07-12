// Like / Unlike brano
document.addEventListener('click', function (e) {
  const likeBtn = e.target.closest('.like-btn');
  if (!likeBtn) return;

  const songId = likeBtn.dataset.songId;
  const csrf = likeBtn.dataset.csrf;

  fetch(`/song/${songId}/like/`, {
    method: 'POST',
    headers: { 'X-CSRFToken': csrf, 'Content-Type': 'application/json' },
  })
    .then(r => r.json())
    .then(data => {
      if (data.liked) {
        likeBtn.classList.add('like-btn--active');
      } else {
        likeBtn.classList.remove('like-btn--active');
      }
    })
    .catch(() => console.error('Errore like'));
});

// Segui / Smetti di seguire artista
document.addEventListener('click', function (e) {
  const followBtn = e.target.closest('.follow-btn');
  if (!followBtn) return;

  const artistId = followBtn.dataset.artistId;
  const csrf = followBtn.dataset.csrf;
  

  const artistCard = followBtn.closest('.artist-card');

  fetch(`/artist/${artistId}/follow/`, {
    method: 'POST',
    headers: { 'X-CSRFToken': csrf, 'Content-Type': 'application/json' },
  })
    .then(r => r.json())
    .then(data => {
 
      const seguitiGrid = document.querySelector('#seguiti-grid');

      if (data.following) {
 
        followBtn.classList.add('follow-btn--active');
        followBtn.textContent = 'Seguito';
        
   
        if (seguitiGrid && artistCard) {
      
            const alreadyExists = seguitiGrid.querySelector(`.follow-btn[data-artist-id="${artistId}"]`);
            if (!alreadyExists) {
                const clonedCard = artistCard.cloneNode(true);
                seguitiGrid.appendChild(clonedCard);
            }
        }
      } else {

        followBtn.classList.remove('follow-btn--active');
        followBtn.textContent = 'Segui';
        
        if (seguitiGrid) {
            const cardToRemove = seguitiGrid.querySelector(`.follow-btn[data-artist-id="${artistId}"]`)?.closest('.artist-card');
            if (cardToRemove) {
                cardToRemove.remove();
            }
        }
      }
    })
    .catch(() => console.error('Errore follow'));
});