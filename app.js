/**
 * Interview Bot - Three-Tier Implementation
 * 
 * Tier 1: Natural Language Interface (HTML/CSS + Dynamic DOM)
 * Tier 2: Inference Engine (Logic, Pattern Matching, DB Sync)
 * Tier 3: Knowledge Base (Static knowledge.js + Dynamic Supabase DB)
 */

const SUPABASE_URL = "https://fztpicsblwudjeehssfm.supabase.co";
const SUPABASE_KEY = "sb_publishable_7FHmiN04FTrCfjMsC6XLuQ_RC9D9wrP";

class InterviewBot {
    constructor() {
        // --- Core State ---
        this.currentState = 'WAITING'; // WAITING, DISCOVERY, PREPARING, INTERVIEWING, FEEDBACK
        this.currentQuestionIndex = 0;
        this.discoveryIndex = 0;
        this.userProfile = { id: null };
        this.sessionData = []; 
        this.questions = []; // Populated from Tier 3 Database
        
        // --- Tier 1: UI Elements ---
        this.messagesContainer = document.getElementById('chatMessages');
        this.chatForm = document.getElementById('chatForm');
        this.userInput = document.getElementById('userInput');
        this.progressFill = document.getElementById('progressFill');
        this.progressText = document.getElementById('progressText');
        this.mlFeedbackList = document.getElementById('mlFeedbackList');
        this.avatarVisual = document.getElementById('avatarVisual');
        this.avatarStatus = document.getElementById('avatarStatus');

        // --- Tier 3: DB Initialization ---
        this.db = supabase.createClient(SUPABASE_URL, SUPABASE_KEY);

        this.init();
    }

    async init() {
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleUserSubmit();
        });

        this.addMessage("Sarah is initializing... checking past performance data.", 'bot');
        await this.loadPastHistory(); // ML Trigger
        this.updateAvatar('neutral', 'Ready to help you.');
    }

    // --- Tier 3 & ML Logic: Loading History (The "Learning" component) ---
    async loadPastHistory() {
        try {
            // Get last session from local cache or DB
            const lastUserId = localStorage.getItem('interview_user_id');
            if (!lastUserId) return;

            const { data, error } = await this.db
                .from('learning_history')
                .select('*')
                .eq('user_id', lastUserId)
                .order('session_date', { ascending: false })
                .limit(1);

            if (data && data.length > 0) {
                const lastSession = data[0];
                this.mlFeedbackList.innerHTML = '';
                lastSession.missed_advice.slice(0, 3).forEach(advice => {
                    const li = document.createElement('li');
                    li.innerHTML = `<strong>Note:</strong> ${advice}`;
                    this.mlFeedbackList.appendChild(li);
                });
                
                // Emotional Intelligence: Sarah mentions she 'remembers'
                setTimeout(() => {
                    this.addMessage("I noticed in our last session we struggled a bit with technical details. I've tailored today's track to help you improve there!", 'bot');
                    this.updateAvatar('impressed', 'Remembering you...');
                }, 2000);
            }
        } catch (err) {
            console.error("DB Error:", err);
            this.mlFeedbackList.innerHTML = '<li class="empty-state">Unable to load past patterns.</li>';
        }
    }

    // --- Tier 1: Emotional Visual Management ---
    updateAvatar(state, status) {
        this.avatarVisual.className = ''; 
        this.avatarVisual.classList.add(`avatar-${state}`);
        this.avatarStatus.textContent = status;
        
        if (state === 'thinking') {
            this.avatarVisual.classList.add('avatar-thinking');
        }
    }

    // --- Tier 2: The Inference Engine ---
    analyzeResponse(input, questionObj) {
        const lowerInput = input.toLowerCase();
        // Dynamic pattern mapping from the Database tier
        const foundKeywords = questionObj.ideal_keywords.filter(kw => lowerInput.includes(kw.toLowerCase()));
        const score = (foundKeywords.length / questionObj.ideal_keywords.length) * 100;
        
        return {
            score: score,
            found: foundKeywords,
            missed: questionObj.ideal_keywords.filter(kw => !lowerInput.includes(kw.toLowerCase())),
            advice: questionObj.advice
        };
    }

    addMessage(text, type) {
        const div = document.createElement('div');
        div.className = `message ${type}-message animate-fade-in`;
        div.innerHTML = `<div class="message-bubble">${text}</div>`;
        this.messagesContainer.appendChild(div);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    handleUserSubmit() {
        const input = this.userInput.value.trim();
        if (!input) return;

        this.addMessage(input, 'user');
        this.userInput.value = '';
        this.processInput(input);
    }

    async processInput(input) {
        const lowerInput = input.toLowerCase();

        // 1. Tiered Knowledge Check: Static Facts first (Tier 3 Lower)
        const smallTalkKey = Object.keys(KNOWLEDGE_BASE.smallTalk).find(k => lowerInput.includes(k));
        
        if (this.currentState === 'WAITING') {
            if (lowerInput.includes('yes') || lowerInput.includes('ready') || lowerInput.includes('start') || lowerInput.includes('begin')) {
                this.startDiscovery();
            } else if (smallTalkKey) {
                // Emotional Reaction
                if (['nervous', 'scared'].includes(smallTalkKey)) this.updateAvatar('thinking', 'Supporting...');
                this.addMessage(KNOWLEDGE_BASE.smallTalk[smallTalkKey], 'bot');
            } else if (lowerInput.length < 3) {
                this.updateAvatar('surprised', 'Short answer!');
                this.addMessage("A bit direct! Ready to 'Begin'?", 'bot');
            } else {
                this.addMessage("I'm Sarah. I combine static facts with AI patterns to help you. Say 'Begin' to start.", 'bot');
            }
        } 
        else if (this.currentState === 'DISCOVERY') {
            this.handleDiscovery(input);
        }
        else if (this.currentState === 'INTERVIEWING') {
            this.handleInterviewAnswer(input);
        }
    }

    startDiscovery() {
        this.currentState = 'DISCOVERY';
        this.discoveryIndex = 0;
        this.askNextDiscoveryQuestion();
    }

    askNextDiscoveryQuestion() {
        const q = KNOWLEDGE_BASE.discoveryQuestions[this.discoveryIndex];
        this.updateAvatar('thinking', 'Getting to know you...');
        this.addMessage(q.text, 'bot');
    }

    async handleDiscovery(input) {
        const currentDiscQ = KNOWLEDGE_BASE.discoveryQuestions[this.discoveryIndex];
        this.userProfile[currentDiscQ.key] = input;
        this.discoveryIndex++;

        if (this.discoveryIndex < KNOWLEDGE_BASE.discoveryQuestions.length) {
            this.addMessage("Got it.", 'bot');
            setTimeout(() => this.askNextDiscoveryQuestion(), 800);
        } else {
            this.prepareInterview();
        }
    }

    async prepareInterview() {
        this.currentState = 'PREPARING';
        this.updateAvatar('thinking', 'Syncing with Database...');
        
        // --- Tier 3: Fetching Dynamic Data ---
        const track = this.userProfile.track.toLowerCase().includes('acad') ? 'academic' : 'industry';
        this.userProfile.track = track;

        const { data, error } = await this.db
            .from('interview_questions')
            .select('*')
            .eq('track', track);

        if (error || !data) {
            this.addMessage("Database Tier error. Falling back to local knowledge base.", 'bot');
            this.questions = KNOWLEDGE_BASE.questions[track].map(q => ({
                question_text: q.text,
                ideal_keywords: q.idealKeywords,
                advice: q.advice
            }));
        } else {
            this.questions = data;
        }

        // Tier 3: Persist Profile to DB
        const { data: userData, error: userError } = await this.db
            .from('user_profiles')
            .insert([{
                full_name: "User",
                track: track,
                education: this.userProfile.education,
                target_role: this.userProfile.targetRole,
                top_skill: this.userProfile.topSkill
            }])
            .select();

        if (userData) {
            this.userProfile.id = userData[0].id;
            localStorage.setItem('interview_user_id', this.userProfile.id);
        }

        this.addMessage(`Ready. Based on your profile, I've fetched ${this.questions.length} dynamic questions from my database.`, 'bot');
        
        setTimeout(() => {
            this.currentState = 'INTERVIEWING';
            this.currentQuestionIndex = 0;
            this.askNextQuestion();
        }, 1500);
    }

    askNextQuestion() {
        const q = this.questions[this.currentQuestionIndex];
        this.updateAvatar('thinking', 'Next question...');
        this.addMessage(q.question_text, 'bot');
        this.updateProgress();
    }

    handleInterviewAnswer(input) {
        const currentQ = this.questions[this.currentQuestionIndex];
        const analysis = this.analyzeResponse(input, currentQ);
        
        this.sessionData.push({
            question: currentQ.question_text,
            analysis: analysis
        });

        // Emotional Intelligence
        if (analysis.score > 60) this.updateAvatar('impressed', 'Very good.');
        else if (analysis.score < 20) this.updateAvatar('surprised', 'Are you sure?');
        else this.updateAvatar('neutral', 'Taking notes...');

        this.currentQuestionIndex++;
        
        setTimeout(() => {
            if (this.currentQuestionIndex < this.questions.length) {
                this.askNextQuestion();
            } else {
                this.finishInterview();
            }
        }, 1000);
    }

    updateProgress() {
        const percent = (this.currentQuestionIndex / this.questions.length) * 100;
        this.progressFill.style.width = `${percent}%`;
        this.progressText.textContent = `Question ${this.currentQuestionIndex + 1} of ${this.questions.length}`;
    }

    async finishInterview() {
        this.currentState = 'FEEDBACK';
        this.updateAvatar('impressed', 'Analysis complete.');
        
        const avgScore = this.sessionData.reduce((acc, curr) => acc + curr.analysis.score, 0) / this.sessionData.length;
        const missedAdvice = this.sessionData
            .filter(d => d.analysis.score < 50)
            .map(d => d.analysis.advice);

        // --- ML & Learning Persistence (Tier 3) ---
        if (this.userProfile.id) {
            await this.db.from('learning_history').insert([{
                user_id: this.userProfile.id,
                avg_score: avgScore,
                missed_advice: missedAdvice
            }]);
        }

        this.addMessage(`Session Over. Your strength score: ${avgScore.toFixed(0)}%. I've updated my database with your performance patterns to better prepare you for next time.`, 'bot');
    }
}

// Initializing the Bot
document.addEventListener('DOMContentLoaded', () => {
    window.interviewCoach = new InterviewBot();
});
