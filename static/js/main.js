// Global variables
let player;
let currentVideoId = "";
let questionsUnlocked = false;
let checkInterval;
let hasRecommend = false;

function onYouTubeIframeAPIReady() {
    const metaBtn = document.getElementById('meta-data');
    if (!metaBtn) return;

    const firstVideoId = metaBtn.dataset.firstVideo;
    const firstTitle = metaBtn.dataset.firstTitle;

    if (firstVideoId) {
        currentVideoId = firstVideoId;
        document.getElementById('current-video-title').innerText = firstTitle;
        initializePlayer(firstVideoId);
    }
}

function initializePlayer(videoId) {
    player = new YT.Player('player', {
        height: '500',
        width: '100%',
        videoId: videoId,
        playerVars: {
            'playsinline': 1,
            'rel': 0
        },
        events: {
            'onStateChange': onPlayerStateChange
        }
    });
}

function onPlayerStateChange(event) {
    if (event.data == YT.PlayerState.PLAYING) {
        startTracking();
    } else {
        stopTracking();
    }

    if (event.data == YT.PlayerState.ENDED) {
        unlockQuestions();
        markComplete(currentVideoId);
    }
}

function startTracking() {
    stopTracking();
    checkInterval = setInterval(() => {
        if (player && player.getCurrentTime && player.getDuration) {
            const current = player.getCurrentTime();
            const total = player.getDuration();
            if (total > 0) {
                const percent = (current / total) * 100;
                const bar = document.getElementById('watch-progress');
                if (bar) bar.style.width = percent + '%';
            }
        }
    }, 1000);
}

function stopTracking() {
    if (checkInterval) clearInterval(checkInterval);
}

function loadVideo(videoId, title, element) {
    currentVideoId = videoId;
    questionsUnlocked = false;
    document.getElementById('current-video-title').innerText = title;

    // UI Updates
    document.querySelectorAll('.video-item').forEach(el => el.classList.remove('active'));
    element.classList.add('active');

    // Reset Lock
    document.getElementById('locked-overlay').style.display = 'block';
    document.getElementById('questions-content').classList.add('hidden');
    const bar = document.getElementById('watch-progress');
    if (bar) bar.style.width = '0%';

    if (player) {
        player.loadVideoById(videoId);
    } else {
        initializePlayer(videoId);
    }
}

function unlockQuestions() {
    if (questionsUnlocked) return;
    questionsUnlocked = true;

    document.getElementById('locked-overlay').style.display = 'none';
    document.getElementById('questions-content').classList.remove('hidden');

    const metaBtn = document.getElementById('meta-data');
    fetchQuestions(metaBtn.dataset.topic);
}

// Recommend Next Topic
async function fetchRecommendation() {
    if (hasRecommend) return;
    hasRecommend = true;

    const metaBtn = document.getElementById('meta-data');
    const section = document.getElementById('recommendation-section');
    const nameEl = document.getElementById('next-topic-name');
    const linkEl = document.getElementById('next-topic-link');

    section.classList.remove('hidden');

    try {
        const response = await fetch('/recommend_topic', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                topic: metaBtn.dataset.topic,
                course: metaBtn.dataset.course
            })
        });
        const data = await response.json();

        nameEl.innerText = data.next_topic;
        // Link to dashboard with new topic
        const url = `/dashboard?course=${encodeURIComponent(metaBtn.dataset.course)}&subject=${encodeURIComponent(metaBtn.dataset.subject)}&topic=${encodeURIComponent(data.next_topic)}`;
        linkEl.href = url;

    } catch (e) {
        console.error("Failed to recommend", e);
    }
}


function markComplete(videoId) {
    const metaBtn = document.getElementById('meta-data');
    fetch('/track_progress', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            topic: metaBtn.dataset.topic,
            course: metaBtn.dataset.course,
            subject: metaBtn.dataset.subject,
            videoId: videoId,
            watchTime: player ? player.getCurrentTime() : 0,
            completion: 100
        })
    }).then(() => {
        // Trigger recommendation on completion
        fetchRecommendation();
    });
}

// Question Logic
// Question Logic
let currentQuestions = []; // Store questions globally

async function fetchQuestions(topic) {
    const container = document.getElementById('questions-container');
    const loading = document.getElementById('loading-questions');

    if (container.children.length > 0) return;

    try {
        const response = await fetch('/get_questions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic: topic })
        });
        const questions = await response.json();
        currentQuestions = questions; // Store globally

        loading.style.display = 'none';
        container.innerHTML = '';

        questions.forEach((q, index) => {
            const card = document.createElement('div');
            card.className = 'question-card';
            card.innerHTML = `
                <div class="question-text"><strong>Q${index + 1}:</strong> ${q}</div>
                <textarea class="answer-input" id="ans-${index}" rows="3" placeholder="Type your answer here (Optional)..."></textarea>
                <div class="d-flex mt-2">
                    <button class="btn-small" onclick="submitAnswer(${index}, 'ans-${index}', 'feedback-${index}')">
                        <i class="fa-solid fa-check"></i> Verify Answer
                    </button>
                    <button class="btn-secondary ml-2" onclick="document.getElementById('ans-${index}').value='Skipped';">
                        Skip
                    </button>
                </div>
                <div id="feedback-${index}" class="ai-feedback hidden mt-3"></div>
            `;
            container.appendChild(card);
        });

    } catch (error) {
        loading.innerHTML = '<p class="text-danger">Failed to load questions.</p>';
    }
}

async function submitAnswer(index, inputId, feedbackId) {
    const input = document.getElementById(inputId);
    const feedbackEl = document.getElementById(feedbackId);
    let answer = input.value;
    const question = currentQuestions[index]; // Retrieve from global store

    if (!answer.trim()) answer = "Skipped";

    feedbackEl.classList.remove('hidden');
    feedbackEl.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Analyzing...';

    try {
        const response = await fetch('/evaluate_answer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: question,
                answer: answer,
                topic: document.getElementById('meta-data').dataset.topic
            })
        });
        const result = await response.json();

        // Show result with Ideal Answer
        feedbackEl.innerHTML = `
            <div class="mb-2">
                <span class="badge" style="background: ${result.score > 70 ? 'var(--success)' : '#ef4444'}; color: white; padding: 4px 8px; border-radius: 4px;">
                    Score: ${result.score}%
                </span>
                <span class="ml-2 text-muted">${result.feedback}</span>
            </div>
            <div class="ideal-answer">
                <strong><i class="fa-solid fa-star"></i> Ideal Answer:</strong><br>
                ${result.ideal_answer}
            </div>
        `;

    } catch (error) {
        feedbackEl.innerText = "Error evaluating answer.";
    }
}
