// --- 1. Global Configuration ---
const API_BASE_URL = 'http://127.0.0.1:8000';

document.addEventListener('DOMContentLoaded', () => {
    console.log('Candyfloss loaded with Axios connecting to:', API_BASE_URL);

    // --- 2. Authentication (Login) ---
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(loginForm);
            
            try {
                // axios.post
                const response = await axios.post(`${API_BASE_URL}/users/login`, formData);
                const data = response.data; // Axios handles .json() automatically

                localStorage.setItem('user', JSON.stringify(data));
                alert(`Welcome, ${data.fullname}!`);
                window.location.href = 'feed.html'; 
            } catch (error) {
                const msg = error.response ? error.response.data.detail : 'Server is offline';
                alert(`Login failed: ${msg}`);
            }
        });
    }

    // --- 3. Authentication (Signup) ---
    const signupForm = document.getElementById('signup-form');
    if (signupForm) {
        signupForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(signupForm);
            
            try {
                // REPLACED fetch WITH axios.post
                await axios.post(`${API_BASE_URL}/users/signup`, formData);
                alert('Registration successful! Please sign in.');
                window.location.href = 'login.html';
            } catch (error) {
                const detail = error.response ? error.response.data.detail : 'Connection error';
                alert(`Signup failed: ${JSON.stringify(detail)}`);
            }
        });
    }

    // --- 4. Password Toggle (Logic stays the same) ---
    document.querySelectorAll('.password-toggle').forEach(toggle => {
        toggle.addEventListener('click', function () {
            const input = this.closest('.input-group').querySelector('input');
            const icon = this.querySelector('i');
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.replace('fa-eye-slash', 'fa-eye');
            } else {
                input.type = 'password';
                icon.classList.replace('fa-eye', 'fa-eye-slash');
            }
        });
    });

    // --- 5. Feed Initialization ---
    const feedElement = document.querySelector('.feed');
    if (feedElement) {
        // Form listener is now handled at the bottom of the file as per your code
        loadFeedPosts(feedElement);
    }
});

// --- 7. Post & Comment Functions ---

async function loadFeedPosts(container) {
    try {
        // REPLACED fetch WITH axios.get
        const response = await axios.get(`${API_BASE_URL}/posts/`);
        const posts = response.data;
        
        container.querySelectorAll('article.post-card').forEach(p => p.remove());

        posts.forEach(post => {
            const card = createPostCard(post);
            container.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading feed:', error);
    }
}

async function handleCommentCreation(e) {
    e.preventDefault();
    const form = e.target;
    const postId = form.dataset.postId;
    const contentInput = form.querySelector('input[name="comment-content"]');
    const content = contentInput.value;
    
    if (!content.trim()) return;

    const userData = JSON.parse(localStorage.getItem('user'));
    if (!userData) return alert("Login to comment");

    const formData = new FormData();
    formData.append('content', content);
    formData.append('author_id', userData.id); // Fixed: ensure author_id is sent

    try {
        // REPLACED fetch WITH axios.post
        await axios.post(`${API_BASE_URL}/posts/${postId}/comments/`, formData);
        form.reset();
        loadFeedPosts(document.querySelector('.feed'));
    } catch (error) {
        console.error('Comment error:', error);
    }
}

function createPostCard(post) {
    const article = document.createElement('article');
    article.className = 'post-card';
    const timestampText = new Date(post.timestamp).toLocaleDateString();

    let commentsListHTML = '';
    if (post.comments && post.comments.length > 0) {
        post.comments.forEach(comment => {
            const commentAvatar = comment.author_avatar_url || '../assets/images/profile.jpg';
            commentsListHTML += `
                <div class="comment-wrapper" style="display: flex; gap: 10px; margin-bottom: 12px; align-items: flex-start; padding: 0 10px;">
                    <div style="width: 32px; height: 32px; border-radius: 50%; overflow: hidden; flex-shrink: 0; margin-top: 4px;">
                        <img src="${commentAvatar}" style="width: 100%; height: 100%; object-fit: cover;">
                    </div>
                    <div style="background-color: #ffb6c182; padding: 8px 15px; border-radius: 18px; max-width: 85%; display: flex; flex-direction: column;">
                        <strong style="font-size: 0.85em; color: #050505ff; font-weight: 600;">${comment.author_username}</strong>
                        <span style="font-size: 0.9em; color: #050505; line-height: 1.4; word-wrap: break-word;">${comment.content}</span>
                    </div>
                </div>`;
        });
    } else {
        commentsListHTML = '<p style="padding: 5px 10px; font-size: 0.8em; color: #999;">No comments yet.</p>';
    }

    article.innerHTML = `
        <div class="post-header">
          <div class="small-avatar post-avatar-img">
            <img src="${post.author_avatar_url || '../assets/images/profile.jpg'}" alt="Profile" style="width: 100%; height: 100%; object-fit: cover;">
          </div>
          <div>
            <span class="username">${post.author_username}</span>
            <span class="timestamp">${timestampText}</span>
          </div>
        </div>
        <p>${post.content}</p>
        <div class="post-footer">
          <span class="post-action like-btn" style="cursor:pointer;">
            <i class="${post.likes_count > 0 ? 'fas' : 'far'} fa-heart" style="${post.likes_count > 0 ? 'color: var(--clr-primary);' : ''}"></i> 
            <span class="like-count">${post.likes_count || 0}</span>
          </span>
          <span class="post-action comment-count">
            <i class="far fa-comment"></i> ${post.comments_count || 0}
          </span>
        </div>
        <div class="comments-display-container" style="background: #fdfdfd; border-radius: 8px; margin-top: 10px; border: 1px solid #eee;">
            ${commentsListHTML}
        </div>
        <div class="comment-section" style="padding-top:10px; margin-top:10px; border-top:1px solid #eee;">
            <form class="comment-form" data-post-id="${post.id}" style="display:flex; gap:10px;">
                <input type="text" name="comment-content" placeholder="Write a comment..." style="flex-grow:1; border-radius:20px; padding:5px 15px; border:1px solid #ddd;">
                <button type="submit" style="background:none; border:none; color:var(--clr-primary); cursor:pointer;"><i class="fas fa-paper-plane"></i></button>
            </form>
        </div>
    `;

    // LIKE LISTENER 
    const likeBtn = article.querySelector('.like-btn');
    likeBtn.addEventListener('click', async () => {
        try {
            // REPLACED fetch WITH axios.post AND FIXED URL
            const response = await axios.post(`${API_BASE_URL}/posts/${post.id}/like/`);
            const data = response.data;
            
            const countSpan = likeBtn.querySelector('.like-count');
            const icon = likeBtn.querySelector('i');
            
            countSpan.innerText = data.likes_count;
            likeBtn.style.color = 'var(--clr-primary)';
            icon.classList.replace('far', 'fas');
        } catch (error) {
            console.error('Error liking post:', error);
        }
    });

    const commentForm = article.querySelector('.comment-form');
    if (commentForm) {
        commentForm.addEventListener('submit', handleCommentCreation);
    }
    
    return article;
}

// POST CREATION 
document.getElementById('create-post-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const userData = JSON.parse(localStorage.getItem('user'));
    if (!userData) return alert("Please log in first!");

    const formData = new FormData(e.target);
    formData.append('author_id', userData.id); // Fixed: ensure author_id is attached

    try {
        // REPLACED fetch WITH axios.post
        const response = await axios.post(`${API_BASE_URL}/posts/`, formData);

        if (response.status === 200 || response.status === 201) {
            e.target.reset();
            loadFeedPosts(document.querySelector('.feed')); 
        }
    } catch (error) {
        // Silencing background noise but alerting real server errors
        if (error.response) {
            alert("Error: " + JSON.stringify(error.response.data.detail));
        } else {
            console.error("Network Error:", error);
        }
    }
});

function logout() {
    localStorage.removeItem('user');
    window.location.href = 'login.html';
}